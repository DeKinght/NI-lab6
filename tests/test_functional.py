import pytest

from src.manager import Manager
from src.models import Parameters, Bill, Tenant, Transfer


def test_tenants_settlements_sum_equals_apartment_costs():
    manager = Manager(Parameters())

    settlement = manager.get_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlements(settlement)
    assert len(tenants_settlements) == 3
    total = sum(ts.total_due_pln for ts in tenants_settlements)
    assert round(total, 2) == round(settlement.total_due_pln, 2)
    assert round(total, 2) == manager.get_apartment_costs('apart-polanka', 2025, 1)

    manager.bills.append(Bill(apartment='apart-polanka', date_due='2025-04-10',
                              settlement_year=2025, settlement_month=3,
                              amount_pln=1000.0, type='rent'))
    settlement = manager.get_settlement('apart-polanka', 2025, 3)
    total = sum(ts.total_due_pln for ts in manager.create_tenants_settlements(settlement))
    assert round(total, 2) == 1000.0

    del manager.tenants['tenant-2']
    del manager.tenants['tenant-3']
    settlement = manager.get_settlement('apart-polanka', 2025, 1)
    tenants_settlements = manager.create_tenants_settlements(settlement)
    assert len(tenants_settlements) == 1
    assert tenants_settlements[0].total_due_pln == 910.0

    settlement = manager.get_settlement('apart-polanka', 2024, 6)
    total = sum(ts.total_due_pln for ts in manager.create_tenants_settlements(settlement))
    assert total == 0.0