import csv
import os
from datetime import date


BILLS_FILE = "bills.csv"
MEMBERS_FILE = "members.csv"
DEFAULT_MEMBERS = ["Aarav", "Riya", "Kabir"]


def ensure_members_file(filename=MEMBERS_FILE):
    if not os.path.exists(filename):
        with open(filename, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["name"])
            for name in DEFAULT_MEMBERS:
                writer.writerow([name])


def load_members(filename=MEMBERS_FILE):
    ensure_members_file(filename)
    members = []
    with open(filename, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            name = (row.get("name") or "").strip()
            if name and name not in members:
                members.append(name)
    return members


def add_member(members, filename=MEMBERS_FILE):
    name = input("Enter new member name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return

    if any(m.lower() == name.lower() for m in members):
        print(f"'{name}' is already in the member list.")
        return

    members.append(name)
    ensure_members_file(filename)
    with open(filename, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([name])

    print(f"Added '{name}' to the split group.")


def load_bills(filename=BILLS_FILE):
    if not os.path.exists(filename):
        return []

    bills = []
    with open(filename, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                amount = float(row["amount"])
                if amount <= 0:
                    print(f"Skipping non-positive amount in row {row.get('bill_id')}")
                    continue
                bills.append({
                    "bill_id": (row.get("bill_id") or "").strip(),
                    "title": (row.get("title") or "").strip(),
                    "paid_by": (row.get("paid_by") or "").strip(),
                    "amount": amount,
                    "date": (row.get("date") or "").strip(),
                })
            except (ValueError, KeyError, TypeError):
                print(f"Skipping invalid row: {row}")
    return bills


def add_bill(members, filename=BILLS_FILE):
    if not members:
        print("Add at least one member first.")
        return

    title = input("Bill title (e.g., Snacks): ").strip()
    if not title:
        print("Title cannot be empty.")
        return

    print("Members:", ", ".join(members))
    paid_by = input("Paid by: ").strip()
    if paid_by not in members:
        print(f"'{paid_by}' is not a current member. Add them first or pick from the list.")
        return

    try:
        amount = float(input("Amount: ").strip())
        if amount <= 0:
            print("Amount must be greater than 0.")
            return
    except ValueError:
        print("Invalid amount.")
        return

    bill_date = input(f"Date (YYYY-MM-DD, blank for {date.today()}): ").strip()
    if not bill_date:
        bill_date = str(date.today())

    bills = load_bills(filename)
    next_id = str(len(bills) + 1)
    file_exists = os.path.exists(filename) and os.path.getsize(filename) > 0

    with open(filename, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["bill_id", "title", "paid_by", "amount", "date"])
        writer.writerow([next_id, title, paid_by, amount, bill_date])

    print(f"Saved bill '{title}' (Rs. {amount:.2f}) paid by {paid_by}.")


def show_settlements(bills, members):
    if not members:
        print("No members in the group.")
        return
    if not bills:
        print("No bills recorded yet.")
        return

    active_members = list(members)
    for bill in bills:
        payer = bill["paid_by"]
        if payer not in active_members:
            active_members.append(payer)

    total_spent = sum(bill["amount"] for bill in bills)
    fair_share = total_spent / len(active_members)

    paid_by_person = {person: 0.0 for person in active_members}
    for bill in bills:
        paid_by_person[bill["paid_by"]] += bill["amount"]

    balances = {
        person: round(paid_by_person[person] - fair_share, 2)
        for person in active_members
    }

    debtors = [[person, -bal] for person, bal in balances.items() if bal < 0]
    creditors = [[person, bal] for person, bal in balances.items() if bal > 0]

    settlements = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        debtor_name, debt_amt = debtors[i]
        creditor_name, credit_amt = creditors[j]
        payment = round(min(debt_amt, credit_amt), 2)
        settlements.append((debtor_name, creditor_name, payment))

        debtors[i][1] = round(debt_amt - payment, 2)
        creditors[j][1] = round(credit_amt - payment, 2)
        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1

    print(f"\nTotal Bills: Rs. {total_spent:.2f}")
    print(f"Fair Share per Person ({len(active_members)}): Rs. {fair_share:.2f}\n")

    print("--- Balances ---")
    for person in active_members:
        bal = balances[person]
        if bal > 0:
            status = f"gets Rs. {bal:.2f}"
        elif bal < 0:
            status = f"owes Rs. {abs(bal):.2f}"
        else:
            status = "settled (Rs. 0.00)"
        print(f"{person}: paid Rs. {paid_by_person[person]:.2f} | {status}")

    print("\n--- Settlements ---")
    if not settlements:
        print("Everyone is already settled.")
    for debtor, creditor, amount in settlements:
        print(f"{debtor} pays {creditor} Rs. {amount:.2f}")


def print_menu():
    print("\n=== Split-Bill Ledger ===")
    print("1. Add a member")
    print("2. Add a bill")
    print("3. View members and bills")
    print("4. Calculate settlements")
    print("5. Exit")


def main():
    members = load_members()

    while True:
        print_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            add_member(members)
        elif choice == "2":
            add_bill(members)
        elif choice == "3":
            print("\nMembers:", ", ".join(members) if members else "None")
            bills = load_bills()
            if not bills:
                print("No bills found.")
            else:
                print("\n--- Bills ---")
                for b in bills:
                    print(
                        f"[{b['bill_id']}] {b['date']} | {b['title']} | "
                        f"Rs. {b['amount']:.2f} | Paid by {b['paid_by']}"
                    )
        elif choice == "4":
            bills = load_bills()
            show_settlements(bills, members)
        elif choice == "5":
            print("Exiting.")
            break
        else:
            print("Invalid choice. Enter a number from 1 to 5.")


if __name__ == "__main__":
    main()