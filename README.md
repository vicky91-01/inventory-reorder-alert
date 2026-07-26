# Inventory Reorder Alert System

A small Python automation that scans warehouse stock data, flags items running low, and generates a "restock needed" report.

## What it does

- Reads stock data from `stock.csv` (columns: `item_name`, `quantity`, `threshold`)
- Compares each item's quantity against its reorder threshold
- Classifies low-stock items as **Critical** (below 25% of threshold) or **Low** (below threshold, above 25%)
- Suggests a reorder quantity to bring stock back to a healthy level
- Outputs the report three ways:
  1. Printed to console
  2. Written to `restock_report.csv`
  3. Formatted as a simulated restock-alert email (subject + body)
- Handles edge cases gracefully — missing values, zero stock, and malformed rows are skipped with a note instead of crashing the script

## How to run

```bash
python3 inventory_reorder_alert.py stock.csv
```

If no filename is given, it defaults to `stock.csv` in the same folder.

## Files

| File | Description |
|---|---|
| `inventory_reorder_alert.py` | Main script |
| `stock.csv` | Sample input data |
| `restock_report.csv` | Generated output (created after running the script) |

## Approach

Stock data is loaded into a list of dictionaries, one per item. Each row is validated before use — rows with missing names, missing/non-numeric quantities or thresholds are skipped and logged rather than breaking the run. Flagged items are sorted so Critical items appear first, and a suggested reorder quantity is calculated as `(threshold * 1.2) - current quantity`, giving a small buffer above the minimum threshold.

## Possible improvements

With more time: historical usage trend tracking to predict stockouts before they happen, supplier API integration to auto-generate purchase orders, and scheduling as a daily cron job with real SMTP email sending instead of console simulation.
