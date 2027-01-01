"""Additional offline coverage for production parser behavior."""

import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from custom_components.eversource_rates.parser import (
    EversourceParseError,
    parse_delivery_html,
    parse_supply_html,
)

FIXTURES = Path(__file__).parent / "fixtures"
# Saved NH supply dates cover 2026-08-01 through 2027-01-31.
NH_FIXTURE_AS_OF = date(2026, 9, 5)


def test_supply_ignores_unrelated_money_and_whitespace() -> None:
    html = (
        "<h2>Current Supply Rates</h2><p>Rate R will be $0.14009 per kWh "
        "August 1, 2026 through January 31, 2027.</p><p>$99/kWh elsewhere</p>"
    )
    parsed = parse_supply_html(html, today=NH_FIXTURE_AS_OF)
    assert parsed.rate == Decimal("0.14009")
    assert parsed.effective_date.isoformat() == "2026-08-01"


def test_delivery_accepts_reordered_rows_and_unknown_rider() -> None:
    html = (
        (FIXTURES / "sanitized_delivery.html")
        .read_text()
        .replace(
            "<tr><td>Distribution Charge",
            "<tr><td>Future Reliability Rider (per kWh)</td>"
            "<td>0.100<br>(¢/kWh)</td></tr><tr><td>Distribution Charge",
        )
    )
    parsed = parse_delivery_html(html)
    assert parsed.variable_components[
        "future_reliability_rider_per_kwh"
    ].rate == Decimal("0.001")
    assert parsed.variable_rate == Decimal("0.12009")


def test_delivery_rejects_missing_headers() -> None:
    html = (
        (FIXTURES / "sanitized_delivery.html")
        .read_text()
        .replace(
            "<th>Delivery Component</th><th>Current Rate</th>",
            "<th>Thing</th><th>Amount</th>",
        )
    )
    with pytest.raises(EversourceParseError, match="delivery table"):
        parse_delivery_html(html)


def test_delivery_rejects_malformed_units() -> None:
    html = (
        (FIXTURES / "sanitized_delivery.html")
        .read_text()
        .replace("6.727<br>(¢/kWh)", "6.727 bananas")
    )
    with pytest.raises(EversourceParseError, match="unit"):
        parse_delivery_html(html)


def test_supply_rejects_implausible_rate() -> None:
    html = "<h2>Current Supply Rates</h2><p>Rate R will be $19.81 per kWh</p>"
    with pytest.raises(EversourceParseError, match="plausible"):
        parse_supply_html(html, today=NH_FIXTURE_AS_OF)


def test_supply_rejects_malformed_effective_date() -> None:
    """Reject a recognized supply sentence with an impossible effective date."""
    html = (
        "<h2>Current Supply Rates</h2><p>Rate R will be $0.14009 per kWh "
        "February 31, 2026 through January 31, 2027.</p>"
    )
    with pytest.raises(EversourceParseError, match="Malformed supply date"):
        parse_supply_html(html, today=NH_FIXTURE_AS_OF)


def test_supply_rate_class_r_still_parses() -> None:
    """Explicit Rate R remains the only successful supply parse path."""
    html = (
        "<h2>Current Supply Rates</h2><p>Rate R will be $0.14009 per kWh "
        "August 1, 2026 through January 31, 2027.</p>"
    )
    parsed = parse_supply_html(html, rate_class="r", today=NH_FIXTURE_AS_OF)
    assert parsed.rate_class == "r"
    assert parsed.rate == Decimal("0.14009")


def test_supply_rejects_unsupported_rate_class_label() -> None:
    """Refuse to return Rate R numbers labeled as an unsupported rate class."""
    html = (
        "<h2>Current Supply Rates</h2><p>Rate R will be $0.14009 per kWh "
        "August 1, 2026 through January 31, 2027.</p>"
    )
    with pytest.raises(EversourceParseError, match="Unsupported supply rate class"):
        parse_supply_html(html, rate_class="g", today=NH_FIXTURE_AS_OF)


@pytest.mark.parametrize("as_of", [date(2026, 8, 1), date(2027, 1, 31)])
def test_supply_accepts_inclusive_period_boundaries(as_of: date) -> None:
    html = (FIXTURES / "sanitized_supply.html").read_text()
    parsed = parse_supply_html(html, today=as_of)
    assert parsed.rate == Decimal("0.14009")
    assert parsed.effective_date == date(2026, 8, 1)
    assert parsed.expiration_date == date(2027, 1, 31)


@pytest.mark.parametrize("as_of", [date(2026, 7, 31), date(2027, 2, 1)])
def test_supply_rejects_dates_outside_published_window(as_of: date) -> None:
    html = (FIXTURES / "sanitized_supply.html").read_text()
    with pytest.raises(
        EversourceParseError,
        match=re.escape(
            f"No NH Rate R supply period covers {as_of.isoformat()}; "
            "published periods: 2026-08-01 to 2027-01-31"
        ),
    ):
        parse_supply_html(html, today=as_of)


def test_supply_rejects_inverted_window() -> None:
    html = (
        "<h2>Current Supply Rates</h2><p>Rate R will be $0.14009 per kWh "
        "January 31, 2027 through August 1, 2026.</p>"
    )
    with pytest.raises(EversourceParseError, match="Inverted NH Rate R supply period"):
        parse_supply_html(html, today=NH_FIXTURE_AS_OF)


@pytest.mark.parametrize(
    "prose",
    [
        "Rate R will be $0.14009 per kWh August 1, 2026.",
        "Rate R will be $0.14009 per kWh August 1, 2026 through.",
        "Rate R will be $0.14009 per kWh through January 31, 2027.",
    ],
)
def test_supply_rejects_partial_window(prose: str) -> None:
    html = f"<h2>Current Supply Rates</h2><p>{prose}</p>"
    with pytest.raises(
        EversourceParseError, match="Incomplete NH Rate R supply period"
    ):
        parse_supply_html(html, today=NH_FIXTURE_AS_OF)


@pytest.mark.parametrize(
    "prose",
    [
        "Rate R will be $0.14009 per kWh, August 1, 2026 through January 31, 2027.",
        (
            "Rate R will be $0.14009 per kWh for the period "
            "August 1, 2026 through January 31, 2027."
        ),
        "Rate R will be $0.14009 per kWh beginning Aug. 1, 2026.",
    ],
)
def test_supply_rejects_unrecognized_date_phrasing_in_sentence(prose: str) -> None:
    html = f"<h2>Current Supply Rates</h2><p>{prose}</p>"
    with pytest.raises(
        EversourceParseError, match="Unrecognized NH Rate R supply period format"
    ):
        parse_supply_html(html, today=NH_FIXTURE_AS_OF)


def test_supply_accepts_dateless_prose() -> None:
    """Dateless NH prose remains accepted with None effective/expiration dates."""
    html = "<h2>Current Supply Rates</h2><p>Rate R will be $0.14009 per kWh.</p>"
    parsed = parse_supply_html(html, today=date(2028, 6, 15))
    assert parsed.rate == Decimal("0.14009")
    assert parsed.effective_date is None
    assert parsed.expiration_date is None

    next_sentence_html = (
        "<h2>Current Supply Rates</h2>"
        "<p>Rate R will be $0.14009 per kWh. Next filing August 1, 2027.</p>"
    )
    parsed_next = parse_supply_html(next_sentence_html, today=date(2028, 6, 15))
    assert parsed_next.rate == Decimal("0.14009")
    assert parsed_next.effective_date is None
    assert parsed_next.expiration_date is None
