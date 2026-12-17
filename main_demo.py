"""Demo of a simple rent manager: billing, late fees and summaries."""

from __future__ import annotations

import asyncio
import json
import logging
import secrets
from pathlib import Path

logger = logging.getLogger(__name__)

CONFIG = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
OVERDUE_LIMIT_DAYS = 7
FEBRUARY = 2
LEAP_YEAR_CYCLE = 4
MAX_ADJUSTABLE_VALUE = 1000
ADJUSTMENT_RANGE = 5


def load_apartments(path: str = "data/apartments.json") -> dict:
    """Load apartments from a JSON file."""
    with Path(path).open(encoding="utf-8") as file:
        return json.load(file)


class RentManager:
    """Manage tenants, their bills and billing history."""

    def __init__(
        self,
        name: str,
        apartments: dict | None = None,
        tenants: dict | None = None,
    ) -> None:
        """Create a manager with optional apartments and tenants."""
        self.name = name
        self.apartments = apartments or {}
        self.tenants = tenants or {}
        self.history: list[dict] = []

    def add_tenant(self, tenant_id: str, tenant: dict) -> bool:
        """Add a tenant; return False if the identifier is already taken."""
        if tenant_id in self.tenants:
            logger.warning("Tenant %s already exists", tenant_id)
            return False
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        discount: float = 0,
    ) -> float | None:
        """Calculate the bill of a tenant and store it in the history."""
        if tenant_id not in self.tenants:
            return None
        tenant = self.tenants[tenant_id]
        total = tenant.get("rent", 0) + tenant.get("utilities", 0)
        if discount:
            total -= total * discount
        if month == FEBRUARY and year % LEAP_YEAR_CYCLE == 0:
            total += 1
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total},
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Record overdue days and charge a late fee when over the limit."""
        fee = CONFIG["late_fee"] if days > OVERDUE_LIMIT_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        """Write the billing history to a text file and return its path."""
        lines = [
            f"Tenant: {item['tenant']} Month: {item['month']} "
            f"Year: {item['year']} Total: {item['total']}\n"
            for item in self.history
        ]
        Path(output_file).write_text("".join(lines), encoding="utf-8")
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    """Add a small random adjustment to values until one exceeds the limit."""
    adjusted = []
    for value in values:
        if value < 0:
            continue
        if value > MAX_ADJUSTABLE_VALUE:
            break
        offset = secrets.randbelow(2 * ADJUSTMENT_RANGE + 1) - ADJUSTMENT_RANGE
        adjusted.append(value + offset)
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    """Strip whitespace and capitalize names."""
    return [name.strip().title() for name in names]


async def fake_api_call(payload: dict, retries: int = 3) -> dict | None:
    """Simulate an API call that fails on the second attempt."""
    response = None
    for attempt in range(retries):
        if attempt == 1:
            response = {"status": "error"}
            continue
        response = {"status": "ok", "payload": payload}
        break
    await asyncio.sleep(0)
    return response


def pretty_print_tenants(tenants: dict) -> None:
    """Print tenants one per line."""
    for key, value in tenants.items():
        print(key, value)


def describe_names(names: list[str], *, upper: bool = True) -> dict[str, str]:
    """Map each name to its upper or lower case form."""
    return {name: name.upper() if upper else name.lower() for name in names}


def parse_amount(amount: str) -> float:
    """Parse an amount such as '1234.50 PLN'; return 0 for invalid input."""
    try:
        return float(amount.replace("PLN", "").strip())
    except ValueError:
        logger.exception("Could not parse amount %r", amount)
        return 0.0


def describe_sign(value: float) -> str:
    """Return 'negative', 'zero' or 'positive'."""
    if value < 0:
        return "negative"
    if value == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Run the demo scenario."""
    manager = RentManager("Demo", apartments=load_apartments())
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(describe_names(["alice", "bob", "charlie", "dan"]))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
