"""Cleans orders_messy.csv (FAKE sample data) and writes a change log.
Rules are fixed. Anything uncertain is FLAGGED, not guessed."""
import re
import sys
from datetime import datetime

import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "orders_messy.csv"
raw = pd.read_csv(SRC, dtype=str, keep_default_na=False)
df = raw.copy()
log = []
flags = []


def change(i, col, old, new, rule):
    if old != new:
        log.append({"row": i + 2, "order_id": df.at[i, "order_id"], "column": col,
                    "old": old, "new": new, "rule": rule})


def flag(i, col, value, reason):
    flags.append({"row": i + 2, "order_id": df.at[i, "order_id"], "column": col,
                  "value": value, "reason": reason})


empty = df.apply(lambda r: all(v.strip() == "" for v in r), axis=1)
n_empty = int(empty.sum())
df = df[~empty].copy()
df = df.reset_index(drop=True)

for c in df.columns:
    for i, v in df[c].items():
        new = re.sub(r"\s+", " ", v).strip()
        change(i, c, v, new, "trim spaces")
        df.at[i, c] = new

for i, v in df["customer"].items():
    new = v.title()
    change(i, "customer", v, new, "name to Title Case")
    df.at[i, "customer"] = new

for i, v in df["email"].items():
    new = v.lower().replace(" at ", "@")
    change(i, "email", v, new, "email lowercase / ' at ' to @")
    df.at[i, "email"] = new
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", new):
        flag(i, "email", new, "not a valid email")

CMAP = {"uk": "United Kingdom", "u.k.": "United Kingdom", "united kingdom": "United Kingdom",
        "usa": "United States", "us": "United States", "united states": "United States",
        "de": "Germany", "germany": "Germany"}
for i, v in df["country"].items():
    new = CMAP.get(v.lower(), v)
    change(i, "country", v, new, "country standardised")
    df.at[i, "country"] = new
    if v.lower() not in CMAP:
        flag(i, "country", v, "unknown country value")

for i, v in df["status"].items():
    new = v.lower().replace("canceled", "cancelled")
    change(i, "status", v, new, "status lowercase / 'cancelled' spelling")
    df.at[i, "status"] = new

WORDS = {"one": "1", "two": "2", "three": "3"}
for i, v in df["qty"].items():
    new = WORDS.get(v.lower(), v)
    change(i, "qty", v, new, "qty word to number")
    df.at[i, "qty"] = new
    if not new.isdigit():
        flag(i, "qty", v, "qty is not a whole number")

cur = []
for i, v in df["amount"].items():
    u = v.upper()
    currency = "GBP" if "GBP" in u else "EUR" if "EUR" in u else "USD" if ("$" in v or "USD" in u) else ""
    num = re.sub(r"[^\d,.\-]", "", v)
    if "," in num and "." not in num:
        num = num.replace(",", ".")
    num = num.replace(",", "")
    try:
        new = f"{float(num):.2f}"
    except ValueError:
        new = v
        flag(i, "amount", v, "amount not readable")
    change(i, "amount", v, new, "amount to number (currency split)")
    df.at[i, "amount"] = new
    cur.append(currency)
    if currency == "":
        flag(i, "amount", v, "no currency stated")
df["currency"] = cur

for i, v in df["order_date"].items():
    new, why = v, None
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            new = v
        elif re.fullmatch(r"\d{1,2}\.\d{1,2}\.\d{4}", v):
            new = datetime.strptime(v, "%d.%m.%Y").strftime("%Y-%m-%d")
        elif re.fullmatch(r"[A-Za-z]{3} \d{1,2} \d{4}", v):
            new = datetime.strptime(v, "%b %d %Y").strftime("%Y-%m-%d")
        elif re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", v):
            a, b, _ = v.split("/")
            if int(a) > 12:
                new = datetime.strptime(v, "%d/%m/%Y").strftime("%Y-%m-%d")
            elif int(b) > 12:
                new = datetime.strptime(v, "%m/%d/%Y").strftime("%Y-%m-%d")
            elif a == b:
                new = datetime.strptime(v, "%d/%m/%Y").strftime("%Y-%m-%d")
            else:
                why = "ambiguous slash date (day/month or month/day?) - left as is"
        else:
            why = "unknown date format"
    except ValueError:
        why = "invalid date"
    if why:
        flag(i, "order_date", v, why)
    else:
        change(i, "order_date", v, new, "date to YYYY-MM-DD")
        df.at[i, "order_date"] = new

before = len(df)
dups = df[df.duplicated(keep="first")]
for i in dups.index:
    log.append({"row": i + 2, "order_id": df.at[i, "order_id"], "column": "(row)",
                "old": "duplicate row", "new": "removed", "rule": "exact duplicate removed"})
df = df.drop_duplicates(keep="first")
same_id = df[df.duplicated("order_id", keep=False)]
for i in same_id.index:
    flag(i, "order_id", df.at[i, "order_id"], "same order_id appears more than once with different data")

df.to_csv("orders_clean.csv", index=False)
pd.DataFrame(log).to_csv("change_log.csv", index=False)
pd.DataFrame(flags).to_csv("needs_review.csv", index=False)

print("---- SUMMARY (fake sample data) ----")
print(f"rows in            : {len(raw)}")
print(f"empty rows removed : {n_empty}")
print(f"duplicates removed : {before - len(df)}")
print(f"rows out           : {len(df)}")
print(f"changes logged     : {len(log)}  -> change_log.csv")
print(f"needs human review : {len(flags)}  -> needs_review.csv")