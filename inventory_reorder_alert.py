"""
Inventory Reorder Alert System
--------------------------------
Reads a stock CSV (item_name, quantity, threshold), flags items running
low, classifies them by priority, suggests a reorder quantity, and
generates a restock report (console + CSV + simulated email alert).

Usage:
    python inventory_reorder_alert.py [path_to_csv]
    (defaults to "stock.csv" in the same folder)
"""

import csv
import sys
import os


INPUT_FILE = sys.argv[1] if len(sys.argv) > 1 else "stock.csv"
OUTPUT_FILE = "restock_report.csv"


def load_stock(filepath):
    """Read the CSV into a list of dicts. Skips/repairs bad rows instead of crashing."""
    stock_items = []
    skipped_rows = []

    if not os.path.exists(filepath):
        print(f"ERROR: Could not find input file '{filepath}'.")
        sys.exit(1)

    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):  # start=2 accounts for header row
            name = (row.get("item_name") or "").strip()
            qty_raw = (row.get("quantity") or "").strip()
            threshold_raw = (row.get("threshold") or "").strip()

            # Edge case: missing name -> can't report on it meaningfully
            if not name:
                skipped_rows.append((i, "missing item name"))
                continue

            # Edge case: missing or non-numeric quantity/threshold
            try:
                qty = int(float(qty_raw)) if qty_raw != "" else None
                threshold = int(float(threshold_raw)) if threshold_raw != "" else None
            except ValueError:
                skipped_rows.append((i, f"non-numeric quantity/threshold for '{name}'"))
                continue

            if qty is None or threshold is None:
                skipped_rows.append((i, f"missing quantity/threshold for '{name}'"))
                continue

            # Edge case: negative values treated as zero stock
            qty = max(qty, 0)
            threshold = max(threshold, 0)

            stock_items.append({
                "item_name": name,
                "quantity": qty,
                "threshold": threshold,
            })

    return stock_items, skipped_rows


def classify_priority(qty, threshold):
    """
    Returns None if stock is healthy, otherwise 'Critical' or 'Low'.
    Critical  = qty below 25% of threshold
    Low       = qty below threshold but at/above 25% of threshold
    """
    if threshold == 0:
        # Can't compute a meaningful percentage; flag anything with zero threshold
        # only if it also has zero stock.
        return "Critical" if qty == 0 else None

    if qty >= threshold:
        return None

    critical_cutoff = threshold * 0.25
    if qty < critical_cutoff:
        return "Critical"
    return "Low"


def build_restock_report(stock_items):
    """Loop through items, compare qty vs threshold, collect ones needing restock."""
    flagged = []
    for item in stock_items:
        priority = classify_priority(item["quantity"], item["threshold"])
        if priority is None:
            continue

        # Bonus: reorder quantity suggestion -> top up to threshold + small buffer (20%)
        target_level = int(item["threshold"] * 1.2) if item["threshold"] > 0 else item["quantity"]
        suggested_reorder_qty = max(target_level - item["quantity"], 0)

        flagged.append({
            "item_name": item["item_name"],
            "quantity": item["quantity"],
            "threshold": item["threshold"],
            "priority": priority,
            "suggested_reorder_qty": suggested_reorder_qty,
        })

    # Show most urgent first
    flagged.sort(key=lambda x: (x["priority"] != "Critical", x["item_name"]))
    return flagged


def print_console_report(flagged, skipped_rows):
    print("=" * 60)
    print("INVENTORY RESTOCK REPORT")
    print("=" * 60)

    if not flagged:
        print("All stock levels are healthy. No restock needed today.\n")
    else:
        for item in flagged:
            print(
                f"[{item['priority']:<8}] {item['item_name']:<25} "
                f"Qty: {item['quantity']:<5} Threshold: {item['threshold']:<5} "
                f"-> Reorder {item['suggested_reorder_qty']} units"
            )
        print(f"\nTotal items needing restock: {len(flagged)}")

    if skipped_rows:
        print("\nNote: the following rows were skipped due to bad/missing data:")
        for row_num, reason in skipped_rows:
            print(f"  - Row {row_num}: {reason}")

    print("=" * 60)


def write_csv_report(flagged, filepath=OUTPUT_FILE):
    """Bonus: export flagged items as a CSV report."""
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["item_name", "quantity", "threshold", "priority", "suggested_reorder_qty"],
        )
        writer.writeheader()
        writer.writerows(flagged)
    print(f"Restock report written to: {filepath}")


def print_simulated_email(flagged):
    """Bonus: format the report as a simulated restock-alert email."""
    print("\n" + "-" * 60)
    print("SIMULATED EMAIL ALERT")
    print("-" * 60)

    if not flagged:
        print("Subject: Daily Stock Check - All Clear\n")
        print("Hi Warehouse Team,\n\nToday's stock scan found no items below threshold. "
              "No action needed.\n\n- Automated Inventory System")
        return

    critical_count = sum(1 for i in flagged if i["priority"] == "Critical")
    subject = f"Restock Alert: {len(flagged)} item(s) need attention ({critical_count} critical)"
    print(f"Subject: {subject}\n")

    body_lines = ["Hi Warehouse Team,", "", "The following items need restocking:", ""]
    for item in flagged:
        body_lines.append(
            f"  - [{item['priority']}] {item['item_name']}: "
            f"{item['quantity']} in stock (threshold {item['threshold']}), "
            f"suggest ordering {item['suggested_reorder_qty']} units."
        )
    body_lines += ["", "Please action critical items first.", "", "- Automated Inventory System"]

    print("\n".join(body_lines))
    print("-" * 60)


def main():
    stock_items, skipped_rows = load_stock(INPUT_FILE)
    flagged = build_restock_report(stock_items)

    print_console_report(flagged, skipped_rows)
    write_csv_report(flagged)
    print_simulated_email(flagged)


if __name__ == "__main__":
    main()
