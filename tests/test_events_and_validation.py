import pytest

from src.manager import Manager
from src.models import ApartmentSettlement, Parameters


def test_apartment_events_report():
    manager = Manager(Parameters())
    manager.load_additional_data()

    events = manager.generate_apartment_events_report('apart-polanka')
    assert len(events) == 3
    assert all(event.apartment == 'apart-polanka' for event in events)

    manager.apartment_events[0].solved = True
    assert len(manager.generate_apartment_events_report('apart-polanka')) == 2
    assert len(manager.generate_apartment_events_report('apart-polanka', only_unsolved=False)) == 3

    with pytest.raises(ValueError):
        manager.generate_apartment_events_report('unknown-apartment')


def test_invalid_month_is_rejected():
    manager = Manager(Parameters())

    with pytest.raises(ValueError):
        manager.get_settlement('apart-polanka', 2025, 13)

    with pytest.raises(ValueError):
        manager.get_debtors('apart-polanka', 2025, 0)

    with pytest.raises(ValueError):
        manager.has_any_bills('apart-polanka', 2025, 13)

    with pytest.raises(ValueError):
        manager.create_tenants_settlements(
            ApartmentSettlement(key='k', apartment='apart-polanka', year=2025, month=13, total_due_pln=0.0)
        )


def test_unknown_apartment():
    manager = Manager(Parameters())

    assert manager.get_settlement('unknown-apartment', 2025, 1) is None

    settlement = ApartmentSettlement(key='k', apartment='unknown-apartment', year=2025, month=1, total_due_pln=0.0)
    assert manager.create_tenants_settlements(settlement) is None

    with pytest.raises(ValueError):
        manager.has_any_bills('unknown-apartment', 2025, 1)


def test_settlement_without_costs(monkeypatch):
    manager = Manager(Parameters())
    monkeypatch.setattr(manager, 'get_apartment_costs', lambda *args: None)

    assert manager.get_settlement('apart-polanka', 2025, 1) is None
