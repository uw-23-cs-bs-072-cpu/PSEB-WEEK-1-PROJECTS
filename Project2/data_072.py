# SAMPLE DATA - made up for practice, not the instructor's file
prices = [
    {"item": "tea", "price": "50", "from": "2026-11-01"},
    {"item": "samosa", "price": "Rs. 40", "from": "2026-11-01"},
    {"item": "chicken roll", "price": "120", "from": "01/11/2026"},
    {"item": "juice", "price": "80", "from": "2026-11-01"},
    {"item": "tea", "price": "60", "from": "2026-11-16"},
]

def row(bill, date, cashier, item, qty, price):
    return {"bill": bill, "date": date, "cashier": cashier,
            "item": item, "qty": qty, "price": price}

sales = [
    row("B001", "2026-11-02", "Ahmed", "Tea", "two", "50"),
    row("B001", "2026-11-02", "Ahmed", " samosa ", "2", "Rs. 40"),
    row("B002", "02/11/2026", "Bilal", "CHICKEN  ROLL", "1", "120"),
    row("B002", "02/11/2026", "Bilal", "Juice", "one", ""),
    row("B003", "2026-11-03", "Kashif", "tea", "3", "40"),
    row("B003", "2026-11-03", "Kashif", "samosa", "2", "40"),
    row("B004", "04/11/2026", "Ahmed", "juice", "2", "Rs. 80"),
    row("B004", "2026-11-04", "Ahmed", " Juice", "two", "80"),     # duplicate
    row("B005", "2026-11-09", "Kashif", "chicken roll", "2", "100"),
    row("B005", "2026-11-09", "Kashif", "juice", "1", "80"),
    row("B006", "10/11/2026", "Bilal", "tea", "1", "50"),
    row("B006", "10/11/2026", "Bilal", "samosa", "three", ""),
    row("B007", "2026-11-12", "Ahmed", "samosa", "0", "40"),       # zero
    row("B008", "2026-11-13", "Bilal", "juice", "-1", "80"),       # bad refund
    row("B009", "2026-11-17", "Ahmed", "tea", "2", "60"),
    row("B009", "2026-11-17", "Ahmed", "samosa", "1", "40"),
    row("B009", "2026-11-17", "Ahmed", "samosa", "-1", "40"),      # good refund
    row("B010", "18/11/2026", "Kashif", "Tea", "2", "50"),         # old price
    row("B010", "18/11/2026", "Kashif", "samosa", "2", "40"),
    row("B011", "2026-11-20", "Bilal", "chicken roll", "1", "Rs. 120"),
    row("B011", "2026-11-20", "Bilal", "juice", "1", "80"),
]
