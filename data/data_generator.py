import argparse
import csv
import json
import random
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path


def iso_ts(dt: datetime) -> str:
    return dt.isoformat()


def write_rows(root: Path, relative_path: str, rows: list[dict], fmt: str = "json") -> None:
    out_file = root / relative_path
    out_file.parent.mkdir(parents=True, exist_ok=True)

    with out_file.open("w", newline="") as handle:
        if fmt == "csv":
            iterator = iter(rows)
            first = next(iterator)
            writer = csv.DictWriter(handle, fieldnames=first.keys())
            writer.writeheader()
            writer.writerow(first)
            writer.writerows(iterator)
        else:
            for row in rows:
                handle.write(json.dumps(row) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scale", type=int, default=1)
    parser.add_argument("--out", default="finlake_data")
    args = parser.parse_args()

    rng = random.Random(42)
    root = Path(args.out)
    root.mkdir(parents=True, exist_ok=True)

    n = 1000 * args.scale
    start = datetime(2026, 1, 1)
    currency_by_country = {"IN": "INR", "US": "USD", "GB": "GBP"}

    customers = [
        {
            "customer_id": f"C{i:07}",
            "name": f"Synthetic Customer {i}",
            "email": f"c{i}@example.invalid",
            "country": rng.choice(["IN", "US", "GB"]),
            "risk_level": rng.choice(["LOW", "MEDIUM", "HIGH"]),
            "kyc_status": "VERIFIED",
            "updated_at": iso_ts(start),
        }
        for i in range(n)
    ]

    accounts = [
        {
            "account_id": f"A{i:07}",
            "customer_id": customer["customer_id"],
            "branch_id": f"B{i % 20:03}",
            "currency": currency_by_country[customer["country"]],
            "opening_balance": "10000.00",
            "status": "ACTIVE",
        }
        for i, customer in enumerate(customers)
    ]

    branches = [
        {
            "branch_id": f"B{i:03}",
            "branch_name": f"Branch {i}",
            "region": f"R{i % 5}",
        }
        for i in range(20)
    ]

    merchants = [
        {
            "merchant_id": f"M{i:04}",
            "category": rng.choice(["FOOD", "TRAVEL", "SERVICES"]),
            "country": rng.choice(["IN", "US", "GB"]),
        }
        for i in range(100)
    ]

    fx_rates = [
        {
            "rate_date": (start + timedelta(days=day)).date().isoformat(),
            "currency": currency,
            "usd_rate": rate,
        }
        for day in range(30)
        for currency, rate in [("INR", "0.012"), ("USD", "1"), ("GBP", "1.25")]
    ]

    write_rows(root, "customers/base.csv", customers, "csv")
    write_rows(root, "accounts/base.csv", accounts, "csv")
    write_rows(root, "branches/base.csv", branches, "csv")
    write_rows(root, "merchants/base.csv", merchants, "csv")
    write_rows(root, "fx/base.csv", fx_rates, "csv")

    for batch in range(10):
        tx_rows = []
        ledger_rows = []
        device_rows = []
        tx_updates = []

        for j in range(1000 * args.scale):
            idx = batch * 1000 * args.scale + j
            account = rng.choice(accounts)
            event_dt = start + timedelta(days=batch, seconds=rng.randrange(86400))
            amount = Decimal(rng.randrange(100, 500000)) / 100
            direction = rng.choice(["DEBIT", "CREDIT"])
            status = rng.choice(["SUCCESS"] * 9 + ["PENDING", "FAILED"])
            tx_id = f"T{idx:09}"

            tx = {
                "transaction_id": tx_id,
                "account_id": account["account_id"],
                "merchant_id": f"M{rng.randrange(100):04}",
                "amount": str(amount),
                "currency": account["currency"],
                "direction": direction,
                "status": status,
                "event_time": iso_ts(event_dt),
                "arrival_time": iso_ts(event_dt + timedelta(days=2 if j % 97 == 0 else 0)),
                "sequence": 1,
                "device": {
                    "id": f"D{rng.randrange(n):07}",
                    "channel": rng.choice(["WEB", "ATM", "MOBILE"]),
                    "country": rng.choice(["IN", "US", "GB"]),
                },
            }

            if j % 113 == 0:
                tx["amount"] = "-10.00"
            if j % 127 == 0:
                tx["account_id"] = "UNKNOWN"
            if batch >= 5:
                tx["network_reference"] = f"N{idx}"

            tx_rows.append(tx)

            if j % 53 == 0:
                tx_rows.append(tx.copy())

            if status == "SUCCESS" and j % 113 and j % 127 and j % 101:
                ledger_rows.append(
                    {
                        "entry_id": f"L{idx:09}",
                        "transaction_id": tx_id,
                        "account_id": account["account_id"],
                        "amount": str(amount),
                        "direction": direction,
                        "posted_at": iso_ts(event_dt),
                    }
                )

            if status == "PENDING":
                tx_updates.append(
                    {
                        "transaction_id": tx_id,
                        "sequence": 2,
                        "status": "SUCCESS",
                        "event_time": iso_ts(event_dt + timedelta(hours=1)),
                    }
                )

            device_rows.append(
                {
                    "event_id": f"E{idx:09}",
                    "customer_id": account["customer_id"],
                    "event_time": iso_ts(event_dt),
                    "device": tx["device"],
                    "signals": [{"type": "login", "value": 1}],
                }
            )

        write_rows(root, f"transactions/batch_{batch:02}.json", tx_rows)
        write_rows(root, f"ledger/batch_{batch:02}.json", ledger_rows)
        write_rows(root, f"device_events/batch_{batch:02}.json", device_rows)
        write_rows(root, f"transaction_cdc/batch_{batch:02}.json", tx_updates)

        customer_changes = []
        for j in range(30 * args.scale):
            customer = customers[(batch * 30 * args.scale + j) % n]
            customer_changes.append(
                {
                    "event_id": f"C{batch}_{j}",
                    "customer_id": customer["customer_id"],
                    "operation": "UPDATE",
                    "sequence": batch + 2,
                    "event_time": iso_ts(start + timedelta(days=batch + 1)),
                    "after": {
                        "risk_level": rng.choice(["LOW", "MEDIUM", "HIGH"]),
                        "kyc_status": rng.choice(["VERIFIED", "REVIEW"]),
                    },
                }
            )

        write_rows(root, f"customer_cdc/batch_{batch:02}.json", customer_changes)

    loans = [
        {
            "loan_id": f"LN{i:07}",
            "customer_id": customers[i]["customer_id"],
            "principal": "25000.00",
            "status": "ACTIVE",
            "issued_at": iso_ts(start),
        }
        for i in range(n // 5)
    ]
    write_rows(root, "loans/base.csv", loans, "csv")

    print(root.resolve())


if __name__ == "__main__":
    main()