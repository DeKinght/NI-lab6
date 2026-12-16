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
@pytest.fixture
def manager_with_own_data():
    manager = Manager(Parameters())
    manager.tenants = {
        'tenant-a': Tenant(name='Anna Test', apartment='apart-polanka', room='room-bigger',
                           rent_pln=1500.0, deposit_pln=3000.0,
                           date_agreement_from='2025-01-01', date_agreement_to='2025-12-31'),
        'tenant-b': Tenant(name='Bartek Test', apartment='apart-polanka', room='room-medium',
                           rent_pln=1400.0, deposit_pln=2800.0,
                           date_agreement_from='2025-01-01', date_agreement_to='2025-12-31'),
        'tenant-c': Tenant(name='Celina Test', apartment='apart-polanka', room='room-smaller',
                           rent_pln=1300.0, deposit_pln=2600.0,
                           date_agreement_from='2025-01-01', date_agreement_to='2025-12-31'),
    }
    manager.transfers = [
        # marzec 2025: Anna płaci całość, Bartek za mało, Celina dwiema ratami (razem całość)
        Transfer(tenant='tenant-a', amount_pln=1500.0, date='2025-03-02', settlement_year=2025, settlement_month=3),
        Transfer(tenant='tenant-b', amount_pln=1000.0, date='2025-03-03', settlement_year=2025, settlement_month=3),
        Transfer(tenant='tenant-c', amount_pln=700.0, date='2025-03-04', settlement_year=2025, settlement_month=3),
        Transfer(tenant='tenant-c', amount_pln=600.0, date='2025-03-20', settlement_year=2025, settlement_month=3),
        # kwiecień 2025: wszyscy nadpłacają
        Transfer(tenant='tenant-a', amount_pln=2000.0, date='2025-04-02', settlement_year=2025, settlement_month=4),
        Transfer(tenant='tenant-b', amount_pln=2000.0, date='2025-04-02', settlement_year=2025, settlement_month=4),
        Transfer(tenant='tenant-c', amount_pln=2000.0, date='2025-04-02', settlement_year=2025, settlement_month=4),
    ]
    return manager


def test_debtors(manager_with_own_data):
    manager = manager_with_own_data

    # tylko Bartek zapłacił mniej niż czynsz
    assert manager.get_debtors('apart-polanka', 3, 2025) == ['Bartek Test']

    # wszyscy zapłacili co najmniej czynsz -> brak dłużników
    assert manager.get_debtors('apart-polanka', 4, 2025) == []

    # brak jakichkolwiek przelewów w maju -> wszyscy są dłużnikami
    assert sorted(manager.get_debtors('apart-polanka', 5, 2025)) == ['Anna Test', 'Bartek Test', 'Celina Test']

    # przelew za inny miesiąc się nie liczy (kwiecień nie spłaca marca)
    assert 'Bartek Test' in manager.get_debtors('apart-polanka', 3, 2025)

    # nieistniejące mieszkanie -> None
    assert manager.get_debtors('nie-ma-takiego', 3, 2025) is None

    # nieprawidłowy miesiąc -> wyjątek
    with pytest.raises(ValueError):
        manager.get_debtors('apart-polanka', 13, 2025)


def test_debtors_only_from_given_apartment(manager_with_own_data):
    manager = manager_with_own_data
    manager.tenants['tenant-a'].apartment = 'inne-mieszkanie'

    # Anna mieszka gdzie indziej, więc nie może być dłużnikiem apart-polanka
    assert 'Anna Test' not in manager.get_debtors('apart-polanka', 5, 2025)
    assert sorted(manager.get_debtors('apart-polanka', 5, 2025)) == ['Bartek Test', 'Celina Test']