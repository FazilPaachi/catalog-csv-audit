#!/usr/bin/env python3
"""
E-commerce Product Catalog CSV Auditor & Shopify Cleaner (Zero Dependencies)

Reads a messy supplier/legacy product CSV, audits common import-breaking defects,
normalizes valid rows into Shopify's standard product CSV schema, and generates a
client-ready Markdown defect audit report.

Privacy rule: Operates strictly on product catalog columns (no customer PII).
"""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple
from urllib.parse import urlparse


SHOPIFY_HEADERS = [
    "Handle",
    "Title",
    "Body (HTML)",
    "Vendor",
    "Type",
    "Tags",
    "Published",
    "Option1 Name",
    "Option1 Value",
    "Variant SKU",
    "Variant Inventory Tracker",
    "Variant Inventory Qty",
    "Variant Inventory Policy",
    "Variant Fulfillment Service",
    "Variant Price",
    "Variant Compare At Price",
    "Image Src",
    "Status",
]


@dataclass
class Defect:
    row_num: int
    sku: str
    severity: str  # "BLOCKER" (row quarantined) or "FIXED" / "WARNING"
    issue: str
    detail: str


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "untitled-product"


def clean_text(text: str) -> Tuple[str, bool]:
    """Strip unsafe <script> blocks, stray HTML tags, and collapse whitespace."""
    original = text or ""
    had_script = bool(re.search(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", original, flags=re.I | re.S))
    cleaned = re.sub(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", "", original, flags=re.I | re.S)
    had_html = bool(re.search(r"<[^>]+>", cleaned))
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    changed = had_script or had_html or (cleaned != original)
    return cleaned, changed


def parse_price(raw: str) -> Tuple[float | None, str]:
    """Extract numeric price from strings like '₹1,299.00', '$14.99', 'INR 520.50'."""
    val = (raw or "").strip()
    if not val:
        return None, "empty"
    cleaned = re.sub(r"^(INR|USD|EUR|GBP|Rs\.?)\s*", "", val, flags=re.I)
    cleaned = cleaned.replace("₹", "").replace("$", "").replace("€", "").replace("£", "").replace(",", "").strip()
    try:
        num = float(cleaned)
    except ValueError:
        return None, f"non-numeric ('{val}')"
    if num <= 0:
        return None, f"non-positive ({num})"
    return round(num, 2), "ok"


def parse_inventory(raw: str) -> Tuple[int, str | None]:
    val = (raw or "").strip()
    if not val:
        return 0, "Blank inventory defaulted to 0"
    try:
        qty = int(float(val))
    except ValueError:
        return 0, f"Non-numeric inventory ('{val}') defaulted to 0"
    if qty < 0:
        return 0, f"Negative inventory ({qty}) clamped to 0"
    return qty, None


def validate_image_url(raw: str) -> Tuple[str, str | None]:
    url = (raw or "").strip()
    if not url:
        return "", "Missing image path/URL"
    parsed = urlparse(url)
    valid_exts = (".jpg", ".jpeg", ".png", ".webp", ".gif")
    if parsed.scheme in ("http", "https") and parsed.netloc:
        if parsed.scheme == "http":
            return "https://" + url[len("http://"):], f"Upgraded insecure http URL to https ('{url}')"
        return url, None
    if not parsed.scheme and url.lower().endswith(valid_exts):
        return url, None
    return "", f"Invalid or unsupported image reference ('{url}') cleared"


def process_catalog(input_path: Path, output_csv: Path, report_md: Path) -> dict:
    defects: List[Defect] = []
    cleaned_rows: List[dict] = []
    seen_skus: set[str] = set()
    total_rows = 0
    quarantined_rows = 0

    with input_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=2):  # 1-indexed header -> data starts at row 2
            total_rows += 1
            sku = (row.get("sku") or "").strip()
            raw_title = (row.get("title") or "").strip()
            title, title_changed = clean_text(raw_title)
            description, desc_changed = clean_text(row.get("description") or "")

            # Check critical blockers that prevent safe Shopify import
            row_blockers: List[Tuple[str, str]] = []
            if not sku:
                row_blockers.append(("Missing SKU", "Empty SKU field; row quarantined for manual assignment"))
            elif sku in seen_skus:
                row_blockers.append(("Duplicate SKU", f"SKU '{sku}' already appeared earlier; duplicate quarantined"))

            if not title:
                row_blockers.append(("Missing Title", "Product title is empty; row quarantined"))

            price, price_status = parse_price(row.get("price") or "")
            if price is None:
                row_blockers.append(("Invalid Price", f"Price invalid ({price_status}); row quarantined"))

            if row_blockers:
                quarantined_rows += 1
                for issue, detail in row_blockers:
                    defects.append(Defect(idx, sku or "(missing)", "BLOCKER", issue, detail))
                continue

            seen_skus.add(sku)

            # Non-blocking fixes & warnings
            if title_changed:
                defects.append(Defect(idx, sku, "FIXED", "Title Whitespace/HTML", "Normalized extra whitespace or HTML in title"))
            if desc_changed:
                defects.append(Defect(idx, sku, "FIXED", "Description HTML/Script Cleaned", "Stripped stray HTML/script tags and normalized spacing"))

            compare_price_str = ""
            raw_compare = (row.get("compare_at_price") or "").strip()
            if raw_compare:
                compare_val, cmp_status = parse_price(raw_compare)
                if compare_val is None:
                    defects.append(Defect(idx, sku, "WARNING", "Invalid Compare-At Price", f"Ignored invalid compare_at_price ({cmp_status})"))
                elif compare_val <= price:
                    defects.append(Defect(idx, sku, "FIXED", "Compare-At <= Price", f"Cleared compare_at_price ({compare_val:.2f}) <= price ({price:.2f})"))
                else:
                    compare_price_str = f"{compare_val:.2f}"

            qty, qty_note = parse_inventory(row.get("inventory_qty") or "")
            if qty_note:
                defects.append(Defect(idx, sku, "FIXED", "Inventory Normalized", qty_note))

            image_url, img_note = validate_image_url(row.get("image_url") or "")
            if img_note:
                severity = "WARNING" if "Missing" in img_note or "Invalid" in img_note else "FIXED"
                defects.append(Defect(idx, sku, severity, "Image URL Issue", img_note))

            tags = ", ".join(t.strip().lower() for t in (row.get("tags") or "").split(",") if t.strip())
            vendor = (row.get("vendor") or "").strip()
            category = (row.get("category") or "").strip()
            opt1_name = (row.get("option1_name") or "Title").strip() or "Title"
            opt1_val = (row.get("option1_value") or "Default Title").strip() or "Default Title"

            cleaned_rows.append({
                "Handle": slugify(f"{title}-{sku}"),
                "Title": title,
                "Body (HTML)": f"<p>{description}</p>" if description else "",
                "Vendor": vendor,
                "Type": category,
                "Tags": tags,
                "Published": "TRUE" if qty > 0 else "FALSE",
                "Option1 Name": opt1_name,
                "Option1 Value": opt1_val,
                "Variant SKU": sku,
                "Variant Inventory Tracker": "shopify",
                "Variant Inventory Qty": qty,
                "Variant Inventory Policy": "deny",
                "Variant Fulfillment Service": "manual",
                "Variant Price": f"{price:.2f}",
                "Variant Compare At Price": compare_price_str,
                "Image Src": image_url,
                "Status": "active" if qty > 0 else "draft",
            })

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with output_csv.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=SHOPIFY_HEADERS)
        writer.writeheader()
        writer.writerows(cleaned_rows)

    issue_counts = Counter(d.issue for d in defects)
    severity_counts = Counter(d.severity for d in defects)

    report_lines = [
        "# E-commerce Catalog Defect Audit Report",
        "",
        f"- **Source File:** `{input_path.name}`",
        f"- **Total Input Rows:** {total_rows}",
        f"- **Import-Ready Clean Rows:** {len(cleaned_rows)}",
        f"- **Quarantined Rows (Blockers):** {quarantined_rows}",
        f"- **Total Issues Detected:** {len(defects)} ({severity_counts['BLOCKER']} blockers, {severity_counts['FIXED']} auto-fixed, {severity_counts['WARNING']} warnings)",
        "",
        "## Issue Summary",
        "",
        "| Issue Type | Count |",
        "| :--- | ---: |",
    ]
    for issue, count in issue_counts.most_common():
        report_lines.append(f"| {issue} | {count} |")

    report_lines.extend([
        "",
        "## Row-Level Audit Log",
        "",
        "| Row | SKU | Severity | Issue | Detail |",
        "| ---: | :--- | :--- | :--- | :--- |",
    ])
    for d in defects:
        report_lines.append(f"| {d.row_num} | `{d.sku}` | **{d.severity}** | {d.issue} | {d.detail} |")

    report_md.parent.mkdir(parents=True, exist_ok=True)
    report_md.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    return {
        "total_rows": total_rows,
        "clean_rows": len(cleaned_rows),
        "quarantined_rows": quarantined_rows,
        "total_defects": len(defects),
        "blockers": severity_counts["BLOCKER"],
        "fixed": severity_counts["FIXED"],
        "warnings": severity_counts["WARNING"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit and clean an e-commerce product catalog CSV into Shopify format.")
    parser.add_argument("--input", default="sample_messy_catalog.csv", help="Path to messy input CSV")
    parser.add_argument("--output", default="output/shopify_import_ready.csv", help="Path to cleaned Shopify CSV")
    parser.add_argument("--report", default="output/defect_audit_report.md", help="Path to Markdown audit report")
    args = parser.parse_args()

    stats = process_catalog(Path(args.input), Path(args.output), Path(args.report))
    print(
        f"Processed {stats['total_rows']} rows -> "
        f"{stats['clean_rows']} clean, {stats['quarantined_rows']} quarantined | "
        f"Defects: {stats['total_defects']} ({stats['blockers']} blockers, {stats['fixed']} fixed, {stats['warnings']} warnings)"
    )


if __name__ == "__main__":
    main()
