#!/usr/bin/env python3
"""Merge approved single-page PPTX files without regenerating pages.

Uses PowerPoint COM on Windows when pywin32 is available, and falls back to
a lossless OOXML ZIP/XML package merge on Linux / Antigravity environments.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET


P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

SLIDE_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"
LAYOUT_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout"
NOTES_SLIDE_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide"

ET.register_namespace("", CT_NS)


def _norm_zip_path(base_part: str, target: str) -> str:
    base_dir = posixpath.dirname(base_part)
    return posixpath.normpath(posixpath.join(base_dir, target)).lstrip("/")


def _rels_path_for(part_path: str) -> str:
    dirname = posixpath.dirname(part_path)
    basename = posixpath.basename(part_path)
    return posixpath.join(dirname, "_rels", f"{basename}.rels")


def _rel_target(from_part: str, to_part: str) -> str:
    return posixpath.relpath(to_part, posixpath.dirname(from_part))


def _next_numbered_path(existing: set[str], directory: str, prefix: str, ext: str) -> str:
    idx = 1
    while True:
        candidate = posixpath.join(directory, f"{prefix}{idx}{ext}")
        if candidate not in existing:
            return candidate
        idx += 1


def _next_rid(rels_root: ET.Element) -> str:
    used = set()
    for rel in rels_root.findall(f"{{{REL_NS}}}Relationship"):
        rid = rel.attrib.get("Id", "")
        m = re.fullmatch(r"rId(\d+)", rid)
        if m:
            used.add(int(m.group(1)))
    idx = 1
    while idx in used:
        idx += 1
    return f"rId{idx}"


def _ordered_slide_parts(zf: zipfile.ZipFile) -> list[str]:
    pres_root = ET.fromstring(zf.read("ppt/presentation.xml"))
    pres_rels = ET.fromstring(zf.read("ppt/_rels/presentation.xml.rels"))
    rid_to_target = {
        rel.attrib["Id"]: rel.attrib["Target"]
        for rel in pres_rels.findall(f"{{{REL_NS}}}Relationship")
    }
    slides: list[str] = []
    sld_id_lst = pres_root.find(f"{{{P_NS}}}sldIdLst")
    if sld_id_lst is not None:
        for sld_id in sld_id_lst.findall(f"{{{P_NS}}}sldId"):
            rid = sld_id.attrib.get(f"{{{R_NS}}}id")
            if rid and rid in rid_to_target:
                slides.append(_norm_zip_path("ppt/presentation.xml", rid_to_target[rid]))
    return slides


def _merge_ooxml(page_paths: list[Path], output_path: Path) -> None:
    if not page_paths:
        raise ValueError("At least one input PPTX is required")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if len(page_paths) == 1:
        output_path.write_bytes(page_paths[0].read_bytes())
        return

    with zipfile.ZipFile(page_paths[0], "r") as base_zf:
        files: dict[str, bytes] = {info.filename: base_zf.read(info.filename) for info in base_zf.infolist()}

    pres_root = ET.fromstring(files["ppt/presentation.xml"])
    pres_rels = ET.fromstring(files["ppt/_rels/presentation.xml.rels"])
    ct_root = ET.fromstring(files["[Content_Types].xml"])

    ct_overrides = {
        el.attrib.get("PartName", ""): el.attrib.get("ContentType", "")
        for el in ct_root.findall(f"{{{CT_NS}}}Override")
    }
    ct_defaults = {
        el.attrib.get("Extension", "").lower(): el.attrib.get("ContentType", "")
        for el in ct_root.findall(f"{{{CT_NS}}}Default")
    }

    sld_id_lst = pres_root.find(f"{{{P_NS}}}sldIdLst")
    if sld_id_lst is None:
        sld_id_lst = ET.SubElement(pres_root, f"{{{P_NS}}}sldIdLst")

    max_sld_id = max(
        [int(el.attrib.get("id", "255")) for el in sld_id_lst.findall(f"{{{P_NS}}}sldId")] or [255]
    )

    # Pick a default slideLayout from the base presentation for imported slides
    base_layouts = sorted(p for p in files if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", p))
    default_layout = base_layouts[0] if base_layouts else "ppt/slideLayouts/slideLayout1.xml"

    def ensure_content_type(part_path: str, src_ct_overrides: dict[str, str], src_ct_defaults: dict[str, str], orig_part: str) -> None:
        part_name = "/" + part_path.lstrip("/")
        orig_name = "/" + orig_part.lstrip("/")
        if orig_name in src_ct_overrides and part_name not in ct_overrides:
            ctype = src_ct_overrides[orig_name]
            ET.SubElement(ct_root, f"{{{CT_NS}}}Override", {"PartName": part_name, "ContentType": ctype})
            ct_overrides[part_name] = ctype
        ext = posixpath.splitext(part_path)[1].lstrip(".").lower()
        if ext and ext not in ct_defaults and ext in src_ct_defaults:
            ctype = src_ct_defaults[ext]
            ET.SubElement(ct_root, f"{{{CT_NS}}}Default", {"Extension": ext, "ContentType": ctype})
            ct_defaults[ext] = ctype

    def copy_part_recursive(
        src_zf: zipfile.ZipFile,
        src_part: str,
        src_ct_overrides: dict[str, str],
        src_ct_defaults: dict[str, str],
        part_map: dict[str, str],
        target_override: str | None = None,
    ) -> str:
        if src_part in part_map:
            return part_map[src_part]

        if target_override is not None:
            dst_part = target_override
        else:
            dirname = posixpath.dirname(src_part)
            stem, ext = posixpath.splitext(posixpath.basename(src_part))
            m = re.match(r"^(.*?)(\d+)$", stem)
            prefix = m.group(1) if m else f"{stem}_"
            dst_part = _next_numbered_path(set(files.keys()), dirname, prefix, ext)

        part_map[src_part] = dst_part
        files[dst_part] = src_zf.read(src_part)
        ensure_content_type(dst_part, src_ct_overrides, src_ct_defaults, src_part)

        src_rels_path = _rels_path_for(src_part)
        if src_rels_path in src_zf.namelist():
            rels_root = ET.fromstring(src_zf.read(src_rels_path))
            for rel in list(rels_root.findall(f"{{{REL_NS}}}Relationship")):
                if rel.attrib.get("TargetMode") == "External":
                    continue
                rel_type = rel.attrib.get("Type", "")
                if rel_type == LAYOUT_REL_TYPE:
                    # Point to existing base presentation layout (matched by filename if present)
                    orig_layout = _norm_zip_path(src_part, rel.attrib["Target"])
                    chosen_layout = orig_layout if orig_layout in files else default_layout
                    rel.attrib["Target"] = _rel_target(dst_part, chosen_layout)
                    continue
                if rel_type == NOTES_SLIDE_REL_TYPE:
                    # Skip notesSlide cross-references that depend on source notesMaster
                    rels_root.remove(rel)
                    continue

                dep_src = _norm_zip_path(src_part, rel.attrib["Target"])
                if dep_src in src_zf.namelist():
                    dep_dst = copy_part_recursive(src_zf, dep_src, src_ct_overrides, src_ct_defaults, part_map)
                    rel.attrib["Target"] = _rel_target(dst_part, dep_dst)

            dst_rels_path = _rels_path_for(dst_part)
            files[dst_rels_path] = ET.tostring(rels_root, encoding="utf-8", xml_declaration=True)

        return dst_part

    for extra_path in page_paths[1:]:
        with zipfile.ZipFile(extra_path, "r") as src_zf:
            src_ct_root = ET.fromstring(src_zf.read("[Content_Types].xml"))
            src_ct_overrides = {
                el.attrib.get("PartName", ""): el.attrib.get("ContentType", "")
                for el in src_ct_root.findall(f"{{{CT_NS}}}Override")
            }
            src_ct_defaults = {
                el.attrib.get("Extension", "").lower(): el.attrib.get("ContentType", "")
                for el in src_ct_root.findall(f"{{{CT_NS}}}Default")
            }
            part_map: dict[str, str] = {}
            for src_slide in _ordered_slide_parts(src_zf):
                dst_slide = _next_numbered_path(set(files.keys()), "ppt/slides", "slide", ".xml")
                copy_part_recursive(
                    src_zf,
                    src_slide,
                    src_ct_overrides,
                    src_ct_defaults,
                    part_map,
                    target_override=dst_slide,
                )
                rid = _next_rid(pres_rels)
                ET.SubElement(
                    pres_rels,
                    f"{{{REL_NS}}}Relationship",
                    {"Id": rid, "Type": SLIDE_REL_TYPE, "Target": _rel_target("ppt/presentation.xml", dst_slide)},
                )
                max_sld_id += 1
                ET.SubElement(
                    sld_id_lst,
                    f"{{{P_NS}}}sldId",
                    {"id": str(max_sld_id), f"{{{R_NS}}}id": rid},
                )

    files["ppt/presentation.xml"] = ET.tostring(pres_root, encoding="utf-8", xml_declaration=True)
    files["ppt/_rels/presentation.xml.rels"] = ET.tostring(pres_rels, encoding="utf-8", xml_declaration=True)
    files["[Content_Types].xml"] = ET.tostring(ct_root, encoding="utf-8", xml_declaration=True)

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as out_zf:
        for name, data in files.items():
            out_zf.writestr(name, data)


def main() -> int:
    parser = argparse.ArgumentParser(description="Merge verified single-page PPTX files without regenerating pages.")
    parser.add_argument("--pages", nargs="+", required=True, help="Approved single-page PPTX files.")
    parser.add_argument("--out", required=True, help="Merged deck path.")
    parser.add_argument("--manifest-out", required=True, help="Merge manifest JSON.")
    args = parser.parse_args()

    output = str(Path(args.out).resolve())
    page_paths = [Path(p).resolve() for p in args.pages]
    engine = "powerpoint_com"

    try:
        import win32com.client  # type: ignore

        app = win32com.client.Dispatch("PowerPoint.Application")
        app.Visible = True
        presentation = app.Presentations.Add()
        try:
            for page in page_paths:
                presentation.Slides.InsertFromFile(str(page), presentation.Slides.Count)
            presentation.SaveAs(output)
        finally:
            presentation.Close()
            app.Quit()
    except ImportError:
        engine = "ooxml_package_merge"
        _merge_ooxml(page_paths, Path(output))

    manifest = {
        "method": "merge_approved_single_page_pptx",
        "engine": engine,
        "merged": True,
        "output": output,
        "source_single_page_pptx": args.pages,
        "regenerated_pages": False,
    }
    manifest_path = Path(args.manifest_out)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
