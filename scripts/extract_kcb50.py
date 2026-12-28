#!/usr/bin/env python3
"""
Extract all visible sheets (cell data + embedded images) from
/Users/Owen/牛基科技/交易/科创50指数_588000_数据.xlsx
into structured Markdown and PNG assets for VitePress daily blog posts.

Usage:
  python3 /Users/Owen/workspace/blog/scripts/extract_kcb50.py [--date YYYY-MM-DD] [--force]

Exit codes:
  0: extracted successfully
  2: Excel file has not been updated for target date yet (unless --force)
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import openpyxl

EXCEL_PATH = Path("/Users/Owen/牛基科技/交易/科创50指数_588000_数据.xlsx")
BLOG_DIR = Path("/Users/Owen/workspace/blog/docs/blog")


def resolve_zip_target(base_file: str, target: str) -> str:
    if target.startswith("/"):
        return os.path.normpath(target.lstrip("/")).replace("\\", "/")
    return os.path.normpath(str(Path(base_file).parent / target)).replace("\\", "/")


def get_sheet_drawing_images(xlsx_path: Path) -> dict[str, list[str]]:
    """Map visible sheet name -> list of media paths inside the xlsx zip."""
    result: dict[str, list[str]] = {}
    with zipfile.ZipFile(xlsx_path) as z:
        wb_xml = ET.fromstring(z.read("xl/workbook.xml"))
        wb_rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        ns_main = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        ns_rel = {"r": "http://schemas.openxmlformats.org/package/2006/relationships"}
        r_id_attr = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

        rid_to_target = {
            rel.attrib["Id"]: resolve_zip_target("xl/workbook.xml", rel.attrib["Target"])
            for rel in wb_rels.findall("r:Relationship", ns_rel)
        }

        for sheet in wb_xml.findall(".//m:sheet", ns_main):
            name = sheet.attrib["name"]
            if sheet.attrib.get("state", "visible") != "visible":
                continue
            rid = sheet.attrib.get(r_id_attr)
            if not rid or rid not in rid_to_target:
                continue
            sheet_target = rid_to_target[rid]
            sheet_rels_path = str(
                Path(sheet_target).parent / "_rels" / f"{Path(sheet_target).name}.rels"
            )
            if sheet_rels_path not in z.namelist():
                continue
            sheet_rels = ET.fromstring(z.read(sheet_rels_path))
            images: list[str] = []
            for rel in sheet_rels.findall("r:Relationship", ns_rel):
                if "drawing" not in rel.attrib.get("Type", ""):
                    continue
                drawing_path = resolve_zip_target(sheet_target, rel.attrib["Target"])
                drawing_rels_path = str(
                    Path(drawing_path).parent / "_rels" / f"{Path(drawing_path).name}.rels"
                )
                if drawing_rels_path not in z.namelist():
                    continue
                d_rels = ET.fromstring(z.read(drawing_rels_path))
                for drel in d_rels.findall("r:Relationship", ns_rel):
                    if "image" not in drel.attrib.get("Type", ""):
                        continue
                    img_path = resolve_zip_target(drawing_path, drel.attrib["Target"])
                    if img_path in z.namelist():
                        images.append(img_path)
            if images:
                result[name] = images
    return result


def fmt_val(v, header: str = "") -> str:
    if v is None:
        return ""
    if isinstance(v, datetime.datetime):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, datetime.date):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float):
        if "涨跌幅" in header:
            return f"{v * 100:+.2f}%"
        if "变化率" in header:
            return f"{v:+.2f}%"
        if "变动" in header or "涨跌点" in header:
            return f"{v:+.4f}" if "份额" in header else f"{v:+.2f}"
        if "份额" in header:
            return f"{v:.4f}"
        return f"{v:.2f}"
    return str(v).replace("\n", " ").strip()


def find_refresh_time(wb: openpyxl.Workbook) -> str:
    for name in wb.sheetnames:
        ws = wb[name]
        if ws.sheet_state != "visible":
            continue
        for r in range(1, ws.max_row + 1):
            for c in range(1, min(ws.max_column, 20) + 1):
                val = ws.cell(r, c).value
                if isinstance(val, str) and "刷新时间" in val:
                    for nc in range(c + 1, min(ws.max_column, 20) + 1):
                        nv = ws.cell(r, nc).value
                        if nv is not None and str(nv).strip():
                            return str(nv).strip()
    return ""


def md_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    ncols = max(len(r) for r in rows)
    norm = [r + [""] * (ncols - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(norm[0]) + " |",
        "| " + " | ".join(["---"] * ncols) + " |",
    ]
    for r in norm[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="Target date YYYY-MM-DD (default: today)")
    parser.add_argument("--force", action="store_true", help="Proceed even if not updated today")
    parser.add_argument("--max-dxy-rows", type=int, default=30, help="Recent DXY rows to include")
    args = parser.parse_args()

    if not EXCEL_PATH.exists():
        print(json.dumps({"ok": False, "reason": f"文件不存在: {EXCEL_PATH}"}, ensure_ascii=False))
        return 2

    target_date = args.date or datetime.date.today().strftime("%Y-%m-%d")
    mtime = datetime.datetime.fromtimestamp(EXCEL_PATH.stat().st_mtime)
    mtime_date = mtime.strftime("%Y-%m-%d")

    wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
    refresh_time = find_refresh_time(wb)
    updated_today = (mtime_date == target_date) or refresh_time.startswith(target_date)

    if not updated_today and not args.force:
        print(json.dumps({
            "ok": False,
            "updated": False,
            "target_date": target_date,
            "mtime": mtime.strftime("%Y-%m-%d %H:%M:%S"),
            "refresh_time": refresh_time,
            "reason": "表格尚未更新到今日数据",
        }, ensure_ascii=False))
        return 2

    assets_dir = BLOG_DIR / "assets" / f"kcb50-{target_date}"
    assets_dir.mkdir(parents=True, exist_ok=True)
    sheet_images = get_sheet_drawing_images(EXCEL_PATH)

    extracted_images: dict[str, list[str]] = {}
    with zipfile.ZipFile(EXCEL_PATH) as z:
        for sname, imgs in sheet_images.items():
            saved: list[str] = []
            for idx, img_path in enumerate(imgs, start=1):
                ext = Path(img_path).suffix or ".png"
                safe_name = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", sname)
                out_name = f"{safe_name}_{idx}{ext}"
                out_file = assets_dir / out_name
                out_file.write_bytes(z.read(img_path))
                saved.append(f"./assets/kcb50-{target_date}/{out_name}")
            extracted_images[sname] = saved

    visible_sheets = [n for n in wb.sheetnames if wb[n].sheet_state == "visible"]

    # Build structured Markdown draft
    sections: list[str] = []
    sections.append(f"---\ndate: {target_date}\n---\n")
    sections.append(f"# 科创50（588000）每日数据复盘（{target_date}）\n")
    sections.append(
        f"::: info 数据更新状态\n"
        f"- **数据刷新时间**：{refresh_time or mtime.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"- **文件修改时间**：{mtime.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"- **包含工作表（仅可见）**：{'、'.join(visible_sheets)}\n"
        f":::\n"
    )

    for sname in visible_sheets:
        ws = wb[sname]
        sections.append(f"## {sname}\n")

        if sname == "科创50份额":
            subtitle = ws.cell(2, 1).value
            if subtitle:
                sections.append(f"> {subtitle}\n")
            headers = [str(ws.cell(3, c).value or "").strip() for c in range(1, 5)]
            rows = [headers]
            for r in range(4, ws.max_row + 1):
                d = ws.cell(r, 1).value
                if d is None:
                    break
                rows.append([fmt_val(ws.cell(r, c).value, headers[c - 1]) for c in range(1, 5)])
            if len(rows) > 1:
                latest = rows[1]
                sections.append(
                    f"**最新数据**：交易日期 `{latest[0]}`，截止日份额 **`{latest[1]}` 亿份**，"
                    f"当日变动 **`{latest[2]}` 亿份**（**`{latest[3]}`**）。\n"
                )
                sections.append(md_table(rows) + "\n")

            # Rule notes rows 35-40
            rules = []
            for r in range(34, ws.max_row + 1):
                k = ws.cell(r, 6).value
                v = ws.cell(r, 7).value or ws.cell(r, 8).value or ws.cell(r, 10).value
                if k and v is not None:
                    rules.append(f"- **{str(k).strip()}**：{str(v).strip()}")
            if rules:
                sections.append("<details>\n<summary>口径与异常规则说明</summary>\n\n" + "\n".join(rules) + "\n\n</details>\n")

        elif sname == "美元指数":
            meta_lines = []
            for r in range(1, 6):
                val = ws.cell(r, 1).value
                if val:
                    meta_lines.append(str(val).strip())
            if meta_lines:
                sections.append("> " + "  \n> ".join(meta_lines) + "\n")
            headers = [str(ws.cell(6, c).value or "").strip() for c in range(1, 8)]
            rows = [headers]
            count = 0
            for r in range(7, ws.max_row + 1):
                d = ws.cell(r, 1).value
                if d is None:
                    break
                rows.append([fmt_val(ws.cell(r, c).value, headers[c - 1]) for c in range(1, 8)])
                count += 1
                if count >= args.max_dxy_rows:
                    break
            if len(rows) > 1:
                sections.append(f"以下展示最近 **{len(rows) - 1}** 个交易日数据：\n")
                sections.append(md_table(rows) + "\n")

        else:
            # Generic non-empty table fallback if a sheet has tabular cells
            table_rows: list[list[str]] = []
            if ws.max_row > 1 or ws.max_column > 1:
                for r in range(1, min(ws.max_row, 80) + 1):
                    vals = [ws.cell(r, c).value for c in range(1, min(ws.max_column, 20) + 1)]
                    if any(v is not None and str(v).strip() != "" for v in vals):
                        table_rows.append([fmt_val(v) for v in vals])
                if table_rows:
                    sections.append(md_table(table_rows) + "\n")

        for rel_img in extracted_images.get(sname, []):
            sections.append(f"![{sname}]({rel_img})\n")

    out_md = BLOG_DIR / f"kcb50-{target_date}.md"
    out_md.write_text("\n".join(sections), encoding="utf-8")

    print(json.dumps({
        "ok": True,
        "updated": True,
        "target_date": target_date,
        "mtime": mtime.strftime("%Y-%m-%d %H:%M:%S"),
        "refresh_time": refresh_time,
        "visible_sheets": visible_sheets,
        "markdown_path": str(out_md),
        "images": extracted_images,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
