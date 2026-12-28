# Prototype — E-commerce Catalog CSV Audit & Cleanup

A zero-cost, locally runnable prototype demonstrating the **48-Hour E-commerce Catalog CSV Audit & Import-Ready Cleanup** offer.

## Files Included
- `clean_catalog.py` — Zero-dependency Python 3 script that audits messy product CSVs, quarantines import-blocking rows, normalizes valid rows to Shopify's official CSV schema, and generates a Markdown defect report.
- `sample_messy_catalog.csv` — Synthetic 25-row product catalog containing realistic supplier defects (duplicate/missing SKUs, missing titles, currency-formatted/invalid prices, negative/blank stock, invalid compare-at prices, broken/insecure image URLs, and stray HTML/script tags). Contains **zero customer PII**.
- `output/shopify_import_ready.csv` — Generated import-ready Shopify CSV from running `clean_catalog.py`.
- `output/defect_audit_report.md` — Generated client-ready audit report with summary counts and row-level defect log.
- `index.html` — Responsive 1-page Tailwind CSS offer & before/after demo page.
- `business-model.md` — Concise business model covering customer, offer, payment rails, capacity, and tax/compliance notes.
- `unit-economics.csv` — Spreadsheet-ready unit economics model comparing India (UPI, Razorpay) and global (PayPal, Wise) pilot and post-pilot scenarios.

## How to Run Locally (Windows PowerShell)
```powershell
cd C:\Users\hp\Desktop\startup\RemoteBusinessLab\RemoteBusinessLab\prototype
python clean_catalog.py --input sample_messy_catalog.csv --output output/shopify_import_ready.csv --report output/defect_audit_report.md
```

## How to Preview the Offer Page
Double-click `prototype\index.html` (or open it in any browser).

## Before Sharing Publicly
1. Replace `your-email@example.com` in `index.html` with your real business/contact email.
2. Do **not** publish or send outreach until you have reviewed all copy and verified your UPI / Razorpay / PayPal account details.
