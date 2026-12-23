"""Read product metadata and pricing from All_Products_Ecommerce_Price_List.xlsx."""

import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional

EXCEL_NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
CELL_COL_RE = re.compile(r"^([A-Z]+)")

DEFAULT_EXCEL_PATH = (
    Path(__file__).resolve().parent.parent.parent / "All_Products_Ecommerce_Price_List.xlsx"
)


def _col_index(cell_ref: str) -> int:
    match = CELL_COL_RE.match(cell_ref)
    if not match:
        return 0
    idx = 0
    for ch in match.group(1):
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def _parse_optional_float(value: str) -> Optional[float]:
    cleaned = value.strip()
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def map_category_id(category_path: str, fallback: str = "home-kitchen") -> str:
    """Map an Excel category hierarchy string to a storefront category ID."""
    lower = category_path.lower()
    if lower.startswith("baby"):
        return "baby-kids"
    if lower.startswith("health"):
        return "health-care"
    if lower.startswith("beauty"):
        return "beauty"
    if lower.startswith("food"):
        return "food"
    if lower.startswith("home"):
        return "home-kitchen"
    return fallback


def load_excel_products(excel_path: Path = DEFAULT_EXCEL_PATH) -> Dict[str, Dict[str, object]]:
    """Load sheet1 rows keyed by Product ID (e.g. PROD-001) if the workbook exists."""
    if not excel_path.exists():
        return {}

    with zipfile.ZipFile(excel_path, "r") as zf:
        shared_strings: List[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.findall("s:si", EXCEL_NS):
                text = "".join(
                    t.text or ""
                    for t in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")
                )
                shared_strings.append(text)

        if "xl/worksheets/sheet1.xml" not in zf.namelist():
            return {}

        sheet_root = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))

    rows_by_col: List[Dict[int, str]] = []
    for row in sheet_root.findall(".//s:row", EXCEL_NS):
        row_map: Dict[int, str] = {}
        for cell in row.findall("s:c", EXCEL_NS):
            col = _col_index(cell.attrib.get("r", ""))
            cell_type = cell.attrib.get("t")
            v_node = cell.find("s:v", EXCEL_NS)
            if cell_type == "s" and v_node is not None and v_node.text is not None:
                val = shared_strings[int(v_node.text)]
            elif v_node is not None and v_node.text is not None:
                val = v_node.text
            else:
                val = "".join(
                    t.text or ""
                    for t in cell.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")
                )
            row_map[col] = val
        if row_map:
            rows_by_col.append(row_map)

    if not rows_by_col:
        return {}

    headers = {col: text.strip() for col, text in rows_by_col[0].items()}
    records: Dict[str, Dict[str, object]] = {}

    for order, row_map in enumerate(rows_by_col[1:], start=1):
        named = {headers[col]: row_map.get(col, "").strip() for col in headers}
        product_code = named.get("Product ID", "")
        if not product_code:
            continue
        records[product_code] = {
            "product_code": product_code,
            "name": named.get("Product Title", ""),
            "brand": named.get("Brand", ""),
            "product_type": named.get("Product Type", ""),
            "category_path": named.get("Category", ""),
            "actual_price": _parse_optional_float(named.get("Actual Price", "")),
            "selling_price": _parse_optional_float(named.get("Selling Price", "")),
            "sort_order": order,
        }

    return records
