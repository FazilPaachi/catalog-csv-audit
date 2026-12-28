# E-commerce Catalog Defect Audit Report

- **Source File:** `sample_messy_catalog.csv`
- **Total Input Rows:** 25
- **Import-Ready Clean Rows:** 19
- **Quarantined Rows (Blockers):** 6
- **Total Issues Detected:** 18 (6 blockers, 9 auto-fixed, 3 warnings)

## Issue Summary

| Issue Type | Count |
| :--- | ---: |
| Description HTML/Script Cleaned | 6 |
| Image URL Issue | 3 |
| Duplicate SKU | 2 |
| Inventory Normalized | 2 |
| Invalid Price | 2 |
| Missing Title | 1 |
| Compare-At <= Price | 1 |
| Missing SKU | 1 |

## Row-Level Audit Log

| Row | SKU | Severity | Issue | Detail |
| ---: | :--- | :--- | :--- | :--- |
| 2 | `SKU-1001` | **FIXED** | Description HTML/Script Cleaned | Stripped stray HTML/script tags and normalized spacing |
| 3 | `SKU-1002` | **FIXED** | Description HTML/Script Cleaned | Stripped stray HTML/script tags and normalized spacing |
| 4 | `SKU-1001` | **BLOCKER** | Duplicate SKU | SKU 'SKU-1001' already appeared earlier; duplicate quarantined |
| 5 | `SKU-1003` | **BLOCKER** | Missing Title | Product title is empty; row quarantined |
| 6 | `SKU-1004` | **FIXED** | Description HTML/Script Cleaned | Stripped stray HTML/script tags and normalized spacing |
| 6 | `SKU-1004` | **FIXED** | Compare-At <= Price | Cleared compare_at_price (480.00) <= price (520.50) |
| 7 | `SKU-1005` | **FIXED** | Description HTML/Script Cleaned | Stripped stray HTML/script tags and normalized spacing |
| 7 | `SKU-1005` | **FIXED** | Inventory Normalized | Negative inventory (-5) clamped to 0 |
| 8 | `SKU-1006` | **FIXED** | Inventory Normalized | Non-numeric inventory ('N/A') defaulted to 0 |
| 8 | `SKU-1006` | **WARNING** | Image URL Issue | Invalid or unsupported image reference ('not-a-valid-image') cleared |
| 9 | `SKU-1007` | **FIXED** | Description HTML/Script Cleaned | Stripped stray HTML/script tags and normalized spacing |
| 10 | `SKU-1008` | **BLOCKER** | Invalid Price | Price invalid (non-numeric ('TBD')); row quarantined |
| 11 | `SKU-1009` | **WARNING** | Image URL Issue | Missing image path/URL |
| 13 | `SKU-1010` | **BLOCKER** | Duplicate SKU | SKU 'SKU-1010' already appeared earlier; duplicate quarantined |
| 14 | `(missing)` | **BLOCKER** | Missing SKU | Empty SKU field; row quarantined for manual assignment |
| 15 | `SKU-1011` | **FIXED** | Description HTML/Script Cleaned | Stripped stray HTML/script tags and normalized spacing |
| 17 | `SKU-1013` | **WARNING** | Image URL Issue | Invalid or unsupported image reference ('broken_file.bmp') cleared |
| 20 | `SKU-1016` | **BLOCKER** | Invalid Price | Price invalid (non-positive (-250.0)); row quarantined |
