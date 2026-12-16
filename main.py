import sys

from src.manager import Manager
from src.models import Parameters


def print_section_header(title: str):
    """Print a formatted section header"""
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print(f"{'=' * 70}")


def print_subsection_header(title: str):
    """Print a formatted subsection header"""
    print(f"\n  {title}")
    print(f"  {'-' * 40}")


def format_currency(amount: float) -> str:
    """Format amount as currency"""
    return f"{amount:,.2f} PLN"


def display_apartments(manager):
    """Display all apartments with their rooms and bills"""
    print_section_header("APARTMENTS")
    
    for apartment in manager.apartments.values():
        print(f"\n📍 {apartment.name} ({apartment.key})")
        print(f"   Location: {apartment.location}")
        print(f"   Total Area: {apartment.area_m2} m²")
        
        print_subsection_header("Rooms")
        for room in apartment.rooms.values():
            print(f"      • {room.name:<25} {room.area_m2:>6} m²")
        
        # Find bills for this apartment
        apartment_bills = [bill for bill in manager.bills if bill.apartment == apartment.key]
        if apartment_bills:
            print_subsection_header("Bills")
            for bill in apartment_bills:
                month_year = f"{bill.settlement_month}/{bill.settlement_year}" if bill.settlement_month and bill.settlement_year else "N/A"
                print(f"      • {bill.type:<15} {format_currency(bill.amount_pln):>15}  Due: {bill.date_due}  Period: {month_year}")


def display_tenants(manager):
    """Display all tenants with their details and transfers"""
    print_section_header("TENANTS")
    
    for tenant in manager.tenants.values():
        print(f"\n👤 {tenant.name}")
        print(f"   Apartment: {tenant.apartment}")
        print(f"   Room: {tenant.room}")
        print(f"   Rent: {format_currency(tenant.rent_pln)}/month")
        print(f"   Deposit: {format_currency(tenant.deposit_pln)}")
        print(f"   Agreement: {tenant.date_agreement_from} to {tenant.date_agreement_to}")
        
        # Find transfers for this tenant
        tenant_transfers = [transfer for transfer in manager.transfers if transfer.tenant == tenant.name]
        if tenant_transfers:
            print_subsection_header("Transfers")
            for transfer in tenant_transfers:
                month_year = f"{transfer.settlement_month}/{transfer.settlement_year}" if transfer.settlement_month and transfer.settlement_year else "N/A"
                print(f"      • {format_currency(transfer.amount_pln):>15}  Date: {transfer.date}  Period: {month_year}")


def display_monthly_settlement(manager, apartment_key: str, year: int, month: int):
    """Display the settlement of one apartment for one month"""
    if apartment_key not in manager.apartments:
        print(f"Błąd: mieszkanie '{apartment_key}' nie istnieje.")
        print(f"Dostępne mieszkania: {', '.join(manager.apartments)}")
        return

    apartment = manager.apartments[apartment_key]
    settlement = manager.get_settlement(apartment_key, year, month)
    tenants_settlements = manager.create_tenants_settlements(settlement)
    debtors = manager.get_debtors(apartment_key, month, year)

    print_section_header(f"ROZLICZENIE {month:02d}/{year}  -  {apartment.name} ({apartment_key})")

    print_subsection_header("Rachunki")
    bills = [bill for bill in manager.bills
             if bill.apartment == apartment_key and bill.settlement_year == year and bill.settlement_month == month]
    if bills:
        for bill in bills:
            print(f"      • {bill.type:<15} {format_currency(bill.amount_pln):>15}  Termin: {bill.date_due}")
    else:
        print("      (brak rachunków w tym miesiącu)")
    print(f"      {'RAZEM':<17} {format_currency(settlement.total_due_pln):>15}")

    print_subsection_header("Najemcy")
    if not tenants_settlements:
        print("      (brak najemców)")
    for tenant_key, tenant in manager.tenants.items():
        if tenant.apartment != apartment_key:
            continue
        share = next(ts.total_due_pln for ts in tenants_settlements if ts.tenant == tenant.name)
        paid = sum(t.amount_pln for t in manager.transfers
                   if t.tenant == tenant_key and t.settlement_year == year and t.settlement_month == month)
        due = tenant.rent_pln + share
        status = "DŁUŻNIK" if tenant.name in debtors else "OK"
        print(f"\n      👤 {tenant.name}  [{status}]")
        print(f"         Czynsz:            {format_currency(tenant.rent_pln):>15}")
        print(f"         Udział w kosztach: {format_currency(share):>15}")
        print(f"         Do zapłaty:        {format_currency(due):>15}")
        print(f"         Wpłacono:          {format_currency(paid):>15}")
        print(f"         Saldo:             {format_currency(paid - due):>15}")

    print(f"\n{'=' * 70}\n")


if __name__ == '__main__':
    parameters = Parameters()
    manager = Manager(parameters)

    # Użycie: python main.py <klucz_mieszkania> <rok> <miesiąc>
    # Przykład: python main.py apart-polanka 2025 1
    if len(sys.argv) == 4:
        apartment_key = sys.argv[1]
        try:
            year = int(sys.argv[2])
            month = int(sys.argv[3])
        except ValueError:
            print("Rok i miesiąc muszą być liczbami, np.: python main.py apart-polanka 2025 1")
            sys.exit(1)
        if not 1 <= month <= 12:
            print("Miesiąc musi być z zakresu 1-12.")
            sys.exit(1)
        display_monthly_settlement(manager, apartment_key, year, month)
    elif len(sys.argv) == 1:
        display_apartments(manager)
        display_tenants(manager)
        print(f"\n{'=' * 70}\n")
    else:
        print("Użycie: python main.py <klucz_mieszkania> <rok> <miesiąc>")
        print("Przykład: python main.py apart-polanka 2025 1")
        sys.exit(1)