"""New Hampshire Residential Rate R public tariff parsers."""

from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal

from bs4 import BeautifulSoup, Tag

from ..const import EVERSOURCE_TIME_ZONE
from ..models import DeliveryComponent, DeliveryRates, SupplyRate
from .common import (
    EversourceParseError,
    component_key,
    decimal,
    format_published_periods,
    is_summary_row,
    parse_cell,
)

_DATE_TOKEN = r"[A-Za-z]+\s+\d{1,2},\s+\d{4}"
_SUPPLY_PATTERN = re.compile(
    r"Rate\s+R\s+will\s+be\s+\$([0-9]+(?:\.[0-9]+)?)\s+per\s+kWh"
    rf"(?:"
    rf"\s+(?P<start>{_DATE_TOKEN})\s+through\s+(?P<end>{_DATE_TOKEN})"
    rf"|\s+(?:effective\s+|starting\s+|from\s+)?"
    rf"(?P<only_start>{_DATE_TOKEN})(?:\s+through\b)?"
    rf"|\s+through\s+(?P<only_end>{_DATE_TOKEN})"
    rf")?",
    re.IGNORECASE,
)
_SENTENCE_TAIL = re.compile(r"(?:[^.\n]|\.(?=\s*\d))*")
_TRAILING_DATE_TOKEN = re.compile(r"\b[A-Za-z]+\.?\s+\d{1,2},\s+\d{4}\b", re.IGNORECASE)
_KNOWN_COMPONENTS = {
    "distribution charge": "distribution_charge",
    "regulatory reconciliation": "regulatory_reconciliation_adjustment",
    "pole plant adjustment": "pole_plant_adjustment",
    "transmission charge": "transmission_charge",
    "stranded cost recovery": "stranded_cost_recovery_charge",
    "system benefits": "system_benefits_charge",
}
_REQUIRED_COMPONENTS = frozenset(_KNOWN_COMPONENTS.values())


def _parse_date(value: str | None) -> date | None:
    if value is None:
        return None
    try:
        return datetime.strptime(value, "%B %d, %Y").date()
    except ValueError as err:
        raise EversourceParseError(f"Malformed supply date: {value!r}") from err


def _nh_component_key(label: str) -> str:
    normalized = " ".join(label.lower().split())
    for phrase, key in _KNOWN_COMPONENTS.items():
        if phrase in normalized:
            return key
    return component_key(label)


def _validate_supply_window(
    effective_date: date | None,
    expiration_date: date | None,
    *,
    today: date,
) -> None:
    if effective_date is None and expiration_date is None:
        return
    if effective_date is None or expiration_date is None:
        raise EversourceParseError(
            "Incomplete NH Rate R supply period: "
            "both effective and expiration dates are required"
        )
    if effective_date > expiration_date:
        raise EversourceParseError(
            "Inverted NH Rate R supply period: "
            f"{effective_date.isoformat()} to {expiration_date.isoformat()}"
        )
    if not (effective_date <= today <= expiration_date):
        raise EversourceParseError(
            f"No NH Rate R supply period covers {today.isoformat()}"
            f"{format_published_periods([(effective_date, expiration_date)])}"
        )


def parse_supply_html(
    html: str, rate_class: str = "r", *, today: date | None = None
) -> SupplyRate:
    """Extract NH Rate R supply beneath the semantic Current Supply Rates heading.

    When the supply sentence includes an effective window, both dates must be
    present, non-inverted, and cover ``today`` (defaulting to today in
    ``EVERSOURCE_TIME_ZONE``). Supply sentences containing dates in an
    unrecognized format fail closed. Dateless prose without any date remains
    accepted with ``effective_date=None`` and ``expiration_date=None``.
    """
    if rate_class != "r":
        # This parser only recognizes Rate R supply sentences; refuse mislabeling.
        raise EversourceParseError(
            f"Unsupported supply rate class for NH Rate R parser: {rate_class!r}"
        )
    as_of = today or datetime.now(EVERSOURCE_TIME_ZONE).date()
    soup = BeautifulSoup(html, "html.parser")
    heading = next(
        (
            h
            for h in soup.find_all(["h1", "h2", "h3"])
            if "current supply rates" in h.get_text(" ", strip=True).lower()
        ),
        None,
    )
    if heading is None:
        raise EversourceParseError(
            "Could not locate Rate R supply rate (Current Supply Rates section missing)"
        )
    container: Tag = heading.parent if isinstance(heading.parent, Tag) else soup
    text = container.get_text(" ", strip=True)
    match = _SUPPLY_PATTERN.search(text)
    if match is None:
        raise EversourceParseError("Could not locate Rate R supply rate")
    rate = decimal(match.group(1), "supply rate")
    if not Decimal("0") < rate < Decimal("1"):
        raise EversourceParseError(f"Supply rate outside plausible range: {rate}")
    effective_date = _parse_date(match.group("start") or match.group("only_start"))
    expiration_date = _parse_date(match.group("end") or match.group("only_end"))
    if effective_date is None and expiration_date is None:
        tail_match = _SENTENCE_TAIL.match(text, match.end())
        if tail_match and _TRAILING_DATE_TOKEN.search(tail_match.group(0)):
            raise EversourceParseError("Unrecognized NH Rate R supply period format")
    _validate_supply_window(effective_date, expiration_date, today=as_of)
    return SupplyRate(rate, effective_date, expiration_date, rate_class)


def _is_delivery_candidate(table: Tag) -> bool:
    headers = {
        " ".join(th.get_text(" ", strip=True).lower().split())
        for th in table.find_all("th")
    }
    return {"delivery component", "current rate"}.issubset(headers)


def _find_rate_r_delivery_table(soup: BeautifulSoup) -> Tag:
    """Locate the Rate R delivery table by heading proximity, not table ordinal."""
    heading = next(
        (
            h
            for h in soup.find_all(["h1", "h2", "h3"])
            if "current rate r delivery" in h.get_text(" ", strip=True).lower()
        ),
        None,
    )
    if heading is not None:
        for table in heading.find_all_next("table"):
            if _is_delivery_candidate(table):
                return table
        raise EversourceParseError(
            "Could not locate Rate R delivery table near Current Rate R Delivery Rates"
        )

    candidates = [
        table for table in soup.find_all("table") if _is_delivery_candidate(table)
    ]
    if len(candidates) == 1:
        return candidates[0]
    raise EversourceParseError("Could not locate Rate R delivery table")


def parse_delivery_html(html: str) -> DeliveryRates:  # noqa: C901
    """Extract the Rate R table by headers and classify every per-kWh row."""
    soup = BeautifulSoup(html, "html.parser")
    table = _find_rate_r_delivery_table(soup)
    customer_charge: Decimal | None = None
    components: dict[str, DeliveryComponent] = {}
    summary_amount: Decimal | None = None
    for row in table.find_all("tr"):
        cells = row.find_all("td")
        if len(cells) < 2:
            continue
        label, value = (cell.get_text(" ", strip=True) for cell in cells[:2])
        amount, unit = parse_cell(value, label)
        if "customer charge" in label.lower():
            if unit != "USD/month":
                raise EversourceParseError(
                    "Customer charge is not a monthly dollar value"
                )
            if customer_charge is not None and customer_charge != amount:
                raise EversourceParseError("Conflicting values for Customer Charge")
            customer_charge = amount
        elif unit == "USD/kWh":
            if is_summary_row(label):
                if summary_amount is not None and summary_amount != amount:
                    raise EversourceParseError(
                        "Conflicting delivery summary/total row values"
                    )
                summary_amount = amount
                continue
            key = _nh_component_key(label)
            existing = components.get(key)
            if existing is not None and existing.rate != amount:
                raise EversourceParseError(
                    f"Conflicting values for delivery component {key}"
                )
            components[key] = DeliveryComponent(key, label, amount)
    if customer_charge is None:
        raise EversourceParseError("Missing Customer Charge in delivery table")
    if not Decimal("0") < customer_charge < Decimal("200"):
        raise EversourceParseError(
            f"Customer charge outside plausible range: {customer_charge}"
        )
    missing = _REQUIRED_COMPONENTS - components.keys()
    if missing:
        # Fail closed: without evidence that NH Rate R riders can disappear
        # legitimately, a missing historical component is treated as truncated.
        raise EversourceParseError(
            f"Missing required delivery components: {sorted(missing)}"
        )
    parsed = DeliveryRates(customer_charge, components)
    if not Decimal("0") < parsed.variable_rate < Decimal("1"):
        raise EversourceParseError(
            f"Delivery rate outside plausible range: {parsed.variable_rate}"
        )
    if summary_amount is not None and summary_amount != parsed.variable_rate:
        raise EversourceParseError(
            "Delivery summary/total conflicts with component sum: "
            f"{summary_amount} != {parsed.variable_rate}"
        )
    return parsed
