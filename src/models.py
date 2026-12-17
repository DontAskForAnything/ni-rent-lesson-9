"""Data models for the apartment management system."""

from pathlib import Path

from pydantic import BaseModel, TypeAdapter


class Parameters(BaseModel):
    """Configuration parameters for the apartment management system."""

    apartments_json_path: str = "data/apartments.json"
    tenants_json_path: str = "data/tenants.json"
    transfers_json_path: str = "data/transfers.json"
    bills_json_path: str = "data/bills.json"
    tenants_blacklist_json_path: str = "data/tenants_blacklist.json"
    apartment_events_json_path: str = "data/apartment_events.json"

    max_transfer_pln: float = 4500.0
    max_refund_pln: float = 2500.0


class Room(BaseModel):
    """A room model in the apartment."""

    name: str
    area_m2: float


class Apartment(BaseModel):
    """An apartment model containing details about the apartment and its rooms."""

    key: str
    name: str
    location: str
    area_m2: float
    rooms: dict[str, Room]

    @staticmethod
    def from_json_file(file_path: str) -> dict[str, "Apartment"]:
        """Load apartments from a JSON file, indexed by key."""
        content = Path(file_path).read_text(encoding="utf-8")
        return TypeAdapter(dict[str, Apartment]).validate_json(content)


class Tenant(BaseModel):
    """A tenant model in the apartment management system."""

    name: str
    apartment: str
    room: str
    rent_pln: float
    deposit_pln: float
    date_agreement_from: str
    date_agreement_to: str

    @staticmethod
    def from_json_file(file_path: str) -> dict[str, "Tenant"]:
        """Load tenants from a JSON file, indexed by key."""
        content = Path(file_path).read_text(encoding="utf-8")
        return TypeAdapter(dict[str, Tenant]).validate_json(content)


class TenantBlacklistEntry(BaseModel):
    """A blacklist entry for a tenant in the apartment management system."""

    tenant: str
    reason: str

    @staticmethod
    def from_json_file(file_path: str) -> list["TenantBlacklistEntry"]:
        """Load tenant blacklist entries from a JSON file."""
        content = Path(file_path).read_text(encoding="utf-8")
        return TypeAdapter(list[TenantBlacklistEntry]).validate_json(content)


class Transfer(BaseModel):
    """A financial transaction in the apartment management system."""

    amount_pln: float
    date: str
    settlement_year: int | None
    settlement_month: int | None
    tenant: str
    type: str | None = None

    @staticmethod
    def from_json_file(file_path: str) -> list["Transfer"]:
        """Load a list of transfers from a JSON file."""
        content = Path(file_path).read_text(encoding="utf-8")
        return TypeAdapter(list[Transfer]).validate_json(content)


class Bill(BaseModel):
    """A financial obligation in the apartment management system."""

    amount_pln: float
    date_due: str
    apartment: str
    settlement_year: int
    settlement_month: int
    type: str

    @staticmethod
    def from_json_file(file_path: str) -> list["Bill"]:
        """Load a list of bills from a JSON file."""
        content = Path(file_path).read_text(encoding="utf-8")
        return TypeAdapter(list[Bill]).validate_json(content)


class ApartmentSettlement(BaseModel):
    """Financial summary of an apartment.

    Calculated for a given month and year.
    """

    key: str
    apartment: str
    month: int
    year: int
    total_due_pln: float
    total_transfers_pln: float = 0.0
    balance_pln: float = 0.0


class TenantSettlement(BaseModel):
    """Financial summary of a tenant.

    Calculated for a given month and year.
    """

    tenant: str
    apartment_settlement: str
    month: int
    year: int
    total_due_pln: float
    total_transfers_pln: float = 0.0
    balance_pln: float = 0.0


class ApartmentEvent(BaseModel):
    """An event or issue related to an apartment."""

    date: str
    apartment: str
    amount_pln: float | None = None
    tenant: str | None = None
    description: str
    solved: bool = False

    @staticmethod
    def from_json_file(file_path: str) -> list["ApartmentEvent"]:
        """Load apartment events from a JSON file."""
        content = Path(file_path).read_text(encoding="utf-8")
        return TypeAdapter(list[ApartmentEvent]).validate_json(content)
