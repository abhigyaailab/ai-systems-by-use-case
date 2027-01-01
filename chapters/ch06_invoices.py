"""Chapter 6: let arithmetic catch what the model misread. Money is in cents."""


def check_invoice(inv, known_suppliers, seen):
    """Return a list of problems. An empty list means it can go through."""
    problems = []
    if inv["supplier"] not in known_suppliers:
        problems.append("unknown supplier")
    elif inv["bank_account"] != known_suppliers[inv["supplier"]]:
        problems.append("bank account changed")
    for n, line in enumerate(inv["lines"], start=1):
        if line["quantity"] * line["unit_price"] != line["amount"]:
            problems.append(f"line {n} does not multiply")
    if sum(line["amount"] for line in inv["lines"]) + inv["tax"] != inv["total"]:
        problems.append("total does not add up")
    if (inv["supplier"], inv["number"]) in seen:
        problems.append("already received")
    return problems


if __name__ == "__main__":
    invoice = {"supplier": "Northwind Paper", "number": "881", "bank_account": "X1",
               "lines": [{"quantity": 10, "unit_price": 4_50, "amount": 45_00}],
               "tax": 9_00, "total": 64_00}  # the model read 54.00 as 64.00
    print(check_invoice(invoice, {"Northwind Paper": "X1"}, set()))
