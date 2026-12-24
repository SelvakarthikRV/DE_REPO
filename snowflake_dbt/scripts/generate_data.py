"""Write one day's messy source files to /tmp/landing (or the folder given)."""
import csv
import random
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

PRODUCTS = [(1, "Keyboard", "electronics", 49.99), (2, "Mouse", "Electronics", 19.99),
            (3, "Desk", "furniture", 189.00), (4, "Chair", "FURNITURE", 129.50),
            (5, "Notebook", "stationery", 4.25)]
NAMES = ["ava chen", "LIAM SINGH", "Noah Brown", "  mia lopez ", "Omar Ali", "zoe martin"]


def write(folder, name, header, rows):
    with open(folder / f"{name}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def orders_for(day):
    rng = random.Random(day.toordinal())  # same day, same data
    rows = []
    for i in range(1, 51):
        pid, _, _, price = rng.choice(PRODUCTS)
        ts = datetime.combine(day, time()) + timedelta(seconds=rng.randrange(86400))
        rows.append([f"{day:%Y%m%d}-{i:03d}", rng.randint(1, len(NAMES)), pid,
                     rng.randint(1, 4), price, "placed", ts, ts])
    return rows


def main(out):
    today = date.today()
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.combine(today, time())

    write(folder, "customers", ["customer_id", "full_name", "email", "country", "updated_at"],
          [[i, n, f" {n.strip().replace(' ', '.')}@Example.COM", "ca" if i % 2 else "US ", now]
           for i, n in enumerate(NAMES, 1)])
    write(folder, "products", ["product_id", "product_name", "category", "updated_at"],
          [[p, n, c, now] for p, n, c, _ in PRODUCTS])

    orders = orders_for(today)
    orders.append(list(orders[0]))       # duplicate row
    orders[1][1] = ""                    # missing customer
    orders[2][3] = -2                    # impossible quantity
    # late status updates for yesterday's orders
    for row in orders_for(today - timedelta(days=1))[:10]:
        row[5], row[7] = "SHIPPED", now
        orders.append(row)
    write(folder, "orders", ["order_id", "customer_id", "product_id", "quantity", "unit_price",
                             "order_status", "order_ts", "updated_at"], orders)
    print(f"Wrote files for {today} to {folder}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/landing")
