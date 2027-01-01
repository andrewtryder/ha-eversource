"""Prove fixture tariff tests stay valid after saved supply periods expire."""

from __future__ import annotations

import asyncio
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from custom_components.eversource_rates.api import (
    EversourceClient,
    EversourceTariffParseError,
)
from custom_components.eversource_rates.parsers import (
    EversourceParseError,
    parse_tariff,
)
from custom_components.eversource_rates.tariffs import TariffSelection

FIXTURES = Path(__file__).parent / "fixtures"
FIXTURE_AS_OF = date(2026, 9, 5)
# Dates past saved CT (2026-12-31) and MA monthly variable (2026-10-31)
# supply snapshots; 2027-02-01+ is also past MA fixed and NH (2027-01-31).
EXPIRED_WALL_CLOCKS = (
    "2027-01-01 12:00:00-05:00",
    "2027-02-01 12:00:00-05:00",
    "2028-06-15 12:00:00-04:00",
)
ALL_EXPIRED_WALL_CLOCKS = EXPIRED_WALL_CLOCKS[1:]


class _FakeResponse:
    def __init__(self, text: str) -> None:
        self.status = 200
        self._text = text
        self.url = "https://example.test"

    async def __aenter__(self) -> _FakeResponse:
        return self

    async def __aexit__(self, *_args: object) -> None:
        return None

    async def text(self) -> str:
        return self._text


class _FakeSession:
    def __init__(self, supply_html: str, delivery_html: str) -> None:
        self.supply_html = supply_html
        self.delivery_html = delivery_html

    def get(self, url: str, **_kwargs: object) -> _FakeResponse:
        text = self.supply_html if "supply" in url else self.delivery_html
        return _FakeResponse(text)


@pytest.mark.parametrize("wall_clock", EXPIRED_WALL_CLOCKS)
def test_fixture_dispatch_with_explicit_as_of_ignores_wall_clock(
    freezer, wall_clock: str
) -> None:
    """Pinned as-of dates keep NH, CT, and MA fixture dispatch independent of today."""
    freezer.move_to(wall_clock)

    nh_supply, nh_delivery = parse_tariff(
        TariffSelection("nh", "r"),
        (FIXTURES / "sanitized_supply.html").read_text(),
        (FIXTURES / "sanitized_delivery.html").read_text(),
        today=FIXTURE_AS_OF,
    )
    assert nh_supply.rate == Decimal("0.14009")
    assert nh_delivery.customer_charge == Decimal("19.81")

    ct_supply, ct_delivery = parse_tariff(
        TariffSelection("ct", "1"),
        (FIXTURES / "sanitized_ct_supply.html").read_text(),
        (FIXTURES / "sanitized_ct_delivery.html").read_text(),
        today=FIXTURE_AS_OF,
    )
    assert ct_supply.rate == Decimal("0.11577")
    assert ct_delivery.customer_charge == Decimal("9.62")

    wma_supply, wma_delivery = parse_tariff(
        TariffSelection("wma", "r1", supply_plan="fixed"),
        (FIXTURES / "sanitized_wma_supply.html").read_text(),
        (FIXTURES / "sanitized_wma_delivery.html").read_text(),
        today=FIXTURE_AS_OF,
    )
    assert wma_supply.rate == Decimal("0.15934")
    assert wma_delivery.customer_charge == Decimal("10.00")

    ema_supply, ema_delivery = parse_tariff(
        TariffSelection(
            "ema", "r1", supply_plan="monthly_variable", service_area="main"
        ),
        (FIXTURES / "sanitized_ema_supply.html").read_text(),
        (FIXTURES / "sanitized_ema_delivery.html").read_text(),
        today=FIXTURE_AS_OF,
    )
    assert ema_supply.rate == Decimal("0.12888")
    assert ema_delivery.variable_components["energy_efficiency_charge"].rate == Decimal(
        "0.02292"
    )


@pytest.mark.parametrize("wall_clock", EXPIRED_WALL_CLOCKS)
def test_runtime_still_refuses_fixture_periods_that_do_not_cover_today(
    freezer, wall_clock: str
) -> None:
    """Omitting today still uses the clock and fails closed after fixture expiry."""
    freezer.move_to(wall_clock)

    with pytest.raises(EversourceParseError, match="No CT Rate 1 supply period covers"):
        parse_tariff(
            TariffSelection("ct", "1"),
            (FIXTURES / "sanitized_ct_supply.html").read_text(),
            (FIXTURES / "sanitized_ct_delivery.html").read_text(),
        )

    wma_supply_html = (FIXTURES / "sanitized_wma_supply.html").read_text()
    wma_delivery_html = (FIXTURES / "sanitized_wma_delivery.html").read_text()

    with pytest.raises(
        EversourceParseError, match="No MA Monthly Variable period covers"
    ):
        parse_tariff(
            TariffSelection("wma", "r1", supply_plan="monthly_variable"),
            wma_supply_html,
            wma_delivery_html,
        )

    if wall_clock in ALL_EXPIRED_WALL_CLOCKS:
        with pytest.raises(
            EversourceParseError, match="No MA Fixed Basic Service period covers"
        ):
            parse_tariff(
                TariffSelection("wma", "r1", supply_plan="fixed"),
                wma_supply_html,
                wma_delivery_html,
            )

    nh_supply_html = (FIXTURES / "sanitized_supply.html").read_text()
    nh_delivery_html = (FIXTURES / "sanitized_delivery.html").read_text()
    if wall_clock in ALL_EXPIRED_WALL_CLOCKS:
        with pytest.raises(
            EversourceParseError, match="No NH Rate R supply period covers"
        ):
            parse_tariff(
                TariffSelection("nh", "r"),
                nh_supply_html,
                nh_delivery_html,
            )
    else:
        nh_supply, nh_delivery = parse_tariff(
            TariffSelection("nh", "r"),
            nh_supply_html,
            nh_delivery_html,
        )
        assert nh_supply.rate == Decimal("0.14009")
        assert nh_supply.expiration_date == date(2027, 1, 31)
        assert nh_delivery.customer_charge == Decimal("19.81")


def test_api_fixture_fetch_succeeds_when_clock_matches_snapshot(freezer) -> None:
    """API fixture fetches succeed when the frozen clock is inside fixture periods."""
    freezer.move_to("2026-09-05 12:00:00-04:00")
    session = _FakeSession(
        (FIXTURES / "sanitized_ct_supply.html").read_text(),
        (FIXTURES / "sanitized_ct_delivery.html").read_text(),
    )
    rates = asyncio.run(
        EversourceClient(
            session,  # type: ignore[arg-type]
            territory="ct",
            rate_class="1",
        ).async_get_rates()
    )
    assert rates.supply.rate == Decimal("0.11577")
    assert rates.supply.expiration_date == date(2026, 12, 31)


def test_api_fixture_fetch_fails_closed_after_ct_period_expires(freezer) -> None:
    """Live-style API parsing still refuses a CT snapshot that does not cover today."""
    freezer.move_to("2027-01-01 12:00:00-05:00")
    session = _FakeSession(
        (FIXTURES / "sanitized_ct_supply.html").read_text(),
        (FIXTURES / "sanitized_ct_delivery.html").read_text(),
    )
    with pytest.raises(
        EversourceTariffParseError, match="No CT Rate 1 supply period covers 2027-01-01"
    ):
        asyncio.run(
            EversourceClient(
                session,  # type: ignore[arg-type]
                territory="ct",
                rate_class="1",
            ).async_get_rates()
        )
