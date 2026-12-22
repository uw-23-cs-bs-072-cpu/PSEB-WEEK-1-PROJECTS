# Project 2: Canteen Sales Investigation
d1, d2, d3 = 0, 7, 2

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
         "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}

# ---------- CHECK THESE against data_072.py ----------
def read_sale(row):
    return (row["bill"], row["date"], row["cashier"],
            row["item"], row["qty"], row["price"])

def read_price(row):                   # item, price, date it starts
    return row["item"], row["price"], row["from"]

# ---------- Stage 1: cleaning ----------
def clean_item(text):
    return " ".join(text.lower().split())

def clean_qty(text):
    text = text.strip().lower()
    if text in WORDS:
        return WORDS[text]
    digits = text[1:] if text.startswith("-") else text
    if digits.isdecimal():
        return int(text)
    return None

def clean_price(text):                 # "" = blank, None = invalid
    text = text.lower().replace("rs.", "").replace("rs", "").strip()
    if text == "":
        return ""
    if text.replace(".", "", 1).isdecimal():
        return float(text)
    return None

# ---------- Stage 2: dates and prices ----------
def clean_date(text):
    text = text.strip()
    if "/" in text:
        parts = text.split("/")
        if len(parts) != 3:
            return None
        day, month, year = parts
    else:
        digits = text.replace("-", "")
        if len(digits) != 8:
            return None
        year, month, day = digits[:4], digits[4:6], digits[6:]
    if not (year + month + day).isdecimal():
        return None
    if int(year) != 2026 or int(month) != 11 or not 1 <= int(day) <= 30:
        return None
    return "2026-11-" + str(int(day)).zfill(2)

def build_price_list(prices):
    result = {}
    for row in prices:
        item, price, start = read_price(row)
        text = start.strip()
        date = clean_date(text)
        if date is None:               # a start date before November
            if "/" in text:
                day, month, year = text.split("/")
                text = year + month.zfill(2) + day.zfill(2)
            digits = text.replace("-", "")
            date = digits[:4] + "-" + digits[4:6] + "-" + digits[6:]
        item = clean_item(item)
        if item not in result:
            result[item] = []
        result[item].append((date, clean_price(price)))
    return result

def list_price(price_list, item, date):
    best_date, best_price = "", None
    for start, price in price_list.get(item, []):
        if best_date < start <= date:
            best_date, best_price = start, price
    return best_price

# ---------- Stage 3: remove bad rows ----------
def process(sales, price_list):
    good, rejected, duplicates = [], [], []
    seen = set()
    for row in sales:
        bill, date, cashier, item, qty, price = read_sale(row)
        bill = bill.strip().upper()
        cashier = " ".join(cashier.split()).title()
        date = clean_date(date)
        item = clean_item(item)
        qty = clean_qty(qty)
        price = clean_price(price)
        reason = ""
        if bill == "" or cashier == "":
            reason = "missing bill ID or cashier"
        elif date is None:
            reason = "bad date"
        elif list_price(price_list, item, date) is None:
            reason = "unknown item or no list price"
        elif qty is None:
            reason = "bad quantity"
        elif price is None:
            reason = "bad price"
        if reason:
            rejected.append((row, reason))
            continue
        if price == "":
            price = list_price(price_list, item, date)
        key = (bill, date, cashier, item, qty, price)
        if key in seen:
            duplicates.append(row)
            continue
        seen.add(key)
        if qty == 0:
            rejected.append((row, "quantity is zero"))
        elif price <= 0:
            rejected.append((row, "price is not positive"))
        else:
            good.append({"bill": bill, "date": date, "cashier": cashier,
                         "item": item, "qty": qty, "price": price, "raw": row})
    sold = set()                       # (bill, item) pairs that have a sale
    for r in good:
        if r["qty"] > 0:
            sold.add((r["bill"], r["item"]))
    accepted = []
    for r in good:
        if r["qty"] < 0 and (r["bill"], r["item"]) not in sold:
            rejected.append((r["raw"], "refund without a sale on this bill"))
        else:
            accepted.append(r)
    return accepted, rejected, duplicates

# ---------- Stage 4: analysis ----------
def totals_by(rows, field):
    result = {}
    for r in rows:
        result[r[field]] = result.get(r[field], 0) + r["qty"] * r["price"]
    return result

# ---------- Stage 5: sets and sorting ----------
def my_sort(totals):                   # selection sort, highest first
    pairs = list(totals.items())
    for i in range(len(pairs)):
        best = i
        for j in range(i + 1, len(pairs)):
            if pairs[j][1] > pairs[best][1]:
                best = j
        pairs[i], pairs[best] = pairs[best], pairs[i]
    return pairs

def pair_counts(rows):
    bills = {}
    for r in rows:
        if r["qty"] > 0:
            if r["bill"] not in bills:
                bills[r["bill"]] = set()
            bills[r["bill"]].add(r["item"])
    counts = {}
    for names in bills.values():
        for a in names:
            for b in names:
                if a < b:
                    counts[(a, b)] = counts.get((a, b), 0) + 1
    return counts

# ---------- Stage 6: investigation ----------
def investigate(rows, price_list):
    under, proof = {}, {}
    for r in rows:
        correct = list_price(price_list, r["item"], r["date"])  # price ON THAT DATE
        if r["qty"] > 0 and r["price"] < correct:
            name = r["cashier"]
            under[name] = under.get(name, 0) + (correct - r["price"]) * r["qty"]
            if name not in proof:
                proof[name] = []
            if r["bill"] not in proof[name]:
                proof[name].append(r["bill"])
    return under, proof

def main():
    from data_072 import sales, prices
    price_list = build_price_list(prices)
    accepted, rejected, duplicates = process(sales, price_list)

    print("Total:", len(sales), "= accepted", len(accepted), "+ rejected",
          len(rejected), "+ duplicates", len(duplicates))
    for row, reason in rejected:
        print("  Rejected:", reason, row)
    if not accepted:
        print("No accepted rows. Check read_sale and read_price.")
        return

    daily = totals_by(accepted, "date")
    ranked_days = my_sort(daily)
    print("\nNet revenue: Rs.", sum(daily.values()))
    print("\nDaily sales")
    for day in range(1, 31):
        date = "2026-11-" + str(day).zfill(2)
        if date in daily:
            print(" ", date, daily[date])
    print("Best day:", ranked_days[0])
    print("Worst day:", ranked_days[-1])

    print("\nItems ranked by net revenue")
    for item, amount in my_sort(totals_by(accepted, "item")):
        print(" ", item, amount)

    pairs = my_sort(pair_counts(accepted))
    if pairs:
        print("\nMost often bought together:", pairs[0][0], pairs[0][1], "bills")

    under, proof = investigate(accepted, price_list)
    if not under:
        print("\nNo under-charging found")
        return
    print("\nUnder-charged totals:", under)
    name, amount = my_sort(under)[0]
    print("Suspicious cashier:", name)
    print("Total under-charged: Rs.", amount)
    print("Proof bill IDs:", proof[name][:3])

if __name__ == "__main__":
    main()
