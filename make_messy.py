"""Generates a FAKE, deliberately messy order list (Sample project).
All names, emails and numbers are invented. No real customer data."""
import csv
import random

random.seed(7)

FIRST = ["Ayla", "Mark", "Sofia", "Daniel", "Emma", "Liam", "Nora", "Jack", "Mia", "Oscar"]
LAST = ["Stone", "Rivera", "Keller", "Novak", "Hughes", "Doyle", "Frost", "Marsh", "Cole", "Reed"]
COUNTRY = ["UK", "United Kingdom", "uk ", "U.K.", "USA", "United States", "us", "Germany", "DE", "germany"]
STATUS = ["shipped", "Shipped", "SHIPPED", "delivered", "Delivered ", "pending", "Pending", "refunded", "cancelled", "canceled"]
PRODUCT = ["Ceramic Mug", "Linen Tote", "Soy Candle", "Wool Scarf", "Notebook A5"]


def messy_date(i):
    d, m, y = random.randint(1, 28), random.randint(1, 12), 2026
    kind = random.choice(["dot", "iso", "text", "slash"])
    if kind == "dot":
        return f"{d:02d}.{m:02d}.{y}"
    if kind == "iso":
        return f"{y}-{m:02d}-{d:02d}"
    if kind == "text":
        mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m - 1]
        return f"{mon} {d} {y}"
    return f"{d:02d}/{m:02d}/{y}"


def messy_amount():
    v = round(random.uniform(8, 240), 2)
    return random.choice([f"{v}", f"${v}", f"EUR {v}", f"GBP {v:,.2f}", f"{v:,.2f} USD", f"{v}".replace(".", ",")])


rows = []
for i in range(1, 61):
    fn, ln = random.choice(FIRST), random.choice(LAST)
    name = random.choice([f"{fn} {ln}", f"  {fn.lower()}  {ln.upper()} ", f"{fn}  {ln}"])
    email = f"{fn}.{ln}@example.com"
    email = random.choice([email, email.upper(), f" {email} ", email.replace("@", " at ")])
    phone = random.choice(["+44 7700 900" + str(random.randint(100, 999)),
                           "07700-900-" + str(random.randint(100, 999)),
                           "(555) 010-" + str(random.randint(1000, 9999)), ""])
    rows.append({
        "order_id": f"A{1000 + i}",
        "order_date": messy_date(i),
        "customer": name,
        "email": email,
        "phone": phone,
        "country": random.choice(COUNTRY),
        "product": random.choice(PRODUCT),
        "qty": random.choice(["1", "2", "3", "one", "2 "]),
        "amount": messy_amount(),
        "status": random.choice(STATUS),
    })

rows.append(dict(rows[3]))
rows.append(dict(rows[10]))
dup = dict(rows[20])
dup["status"] = "refunded"
rows.insert(25, dup)
rows.insert(40, {k: "" for k in rows[0]})
rows.insert(55, {k: "" for k in rows[0]})

with open("orders_messy.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(f"orders_messy.csv written: {len(rows)} rows (fake data)")