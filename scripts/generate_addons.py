#!/usr/bin/env python3
"""
Generate addons.xml and addons.xml.md5 for a Kodi repository.

Behavior:
- Scans `addons/` for addon folders containing addon.xml
- Scans `packages/` for zip files and reads addon.xml inside each zip
- Writes `addons.xml` with a root <addons> containing each <addon> element
- Writes `addons.xml.md5` (md5 hex digest of addons.xml)

Usage:
    python3 scripts/generate_addons.py
"""
import os
import sys
import zipfile
import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDONS_DIR = ROOT / "addons"
PACKAGES_DIR = ROOT / "packages"
OUTPUT_FILE = ROOT / "addons.xml"
MD5_FILE = ROOT / "addons.xml.md5"

def parse_addon_element_from_string(xml_bytes):
    # Parse the addon.xml bytes and return the <addon> Element
    # We parse into an ElementTree then return the root element (should be <addon>)
    try:
        root = ET.fromstring(xml_bytes)
        if root.tag != 'addon':
            # Try to find addon element inside
            addon_elem = root.find('addon')
            if addon_elem is not None:
                return addon_elem
            raise ValueError("Root is not <addon>")
        return root
    except ET.ParseError as e:
        raise

def get_addon_elements_from_folder(folder_path):
    elems = []
    addon_xml = Path(folder_path) / "addon.xml"
    if addon_xml.is_file():
        with addon_xml.open("rb") as f:
            xml_bytes = f.read()
        elem = parse_addon_element_from_string(xml_bytes)
        elems.append(elem)
    return elems

def get_addon_elements_from_zip(zip_path):
    elems = []
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            # find addon.xml in zip (root or any subdir)
            candidates = [n for n in z.namelist() if n.lower().endswith("addon.xml")]
            if not candidates:
                return elems
            # pick the first addon.xml
            with z.open(candidates[0]) as f:
                xml_bytes = f.read()
            elem = parse_addon_element_from_string(xml_bytes)
            elems.append(elem)
    except zipfile.BadZipFile:
        print(f"Warning: bad zip file {zip_path}", file=sys.stderr)
    except Exception as e:
        print(f"Warning: could not read addon.xml from {zip_path}: {e}", file=sys.stderr)
    return elems

def build_addons_xml(addon_elements):
    addons_root = ET.Element("addons")
    for e in addon_elements:
        # append a copy of the element to avoid reparenting issues
        addons_root.append(e)
    xml_declaration = '<?xml version="1.0" encoding="UTF-8"?>\n'
    # ET.tostring returns bytes
    body = ET.tostring(addons_root, encoding="utf-8")
    return xml_declaration.encode("utf-8") + body

def main():
    all_elems = []

    # From addons/ folders
    if ADDONS_DIR.exists():
        for entry in sorted(ADDONS_DIR.iterdir()):
            if entry.is_dir():
                elems = get_addon_elements_from_folder(entry)
                if elems:
                    all_elems.extend(elems)

    # From packages/ zip files
    if PACKAGES_DIR.exists():
        for aid in sorted(PACKAGES_DIR.iterdir()):
            if aid.is_dir():
                for zipf in sorted(aid.glob("*.zip")):
                    elems = get_addon_elements_from_zip(zipf)
                    if elems:
                        all_elems.extend(elems)
            else:
                # allow zip files directly in packages/
                if aid.suffix.lower() == ".zip":
                    elems = get_addon_elements_from_zip(aid)
                    if elems:
                        all_elems.extend(elems)

    if not all_elems:
        print("No addons found in addons/ or packages/. Generating empty addons.xml.")
    out_bytes = build_addons_xml(all_elems)

    # Write addons.xml
    with OPEN := OUTPUT_FILE.open("wb"):
        OPEN.write(out_bytes)
    print(f"Wrote {OUTPUT_FILE}")

    # Write md5
    m = hashlib.md5()
    m.update(out_bytes)
    with MD5_FILE.open("w") as f:
        f.write(m.hexdigest())
    print(f"Wrote {MD5_FILE}")

if __name__ == "__main__":
    main()