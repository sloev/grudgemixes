#!/usr/bin/env python3
"""Validate research inbox lead files without publishing or modifying them."""
from pathlib import Path
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
LEADS = ROOT / "inbox" / "leads"
RADAR = ROOT / "_data" / "editorial_radar.yml"
STATUSES = {"new", "triage", "researching", "blocked", "ready", "published", "rejected"}
REQUIRED = ("id", "title", "status", "source_urls", "why_interesting")

def main():
    radar = yaml.safe_load(RADAR.read_text(encoding="utf-8")) or {}
    focus_ids = {item["id"] for item in radar.get("focuses", [])}
    files = sorted(LEADS.glob("*.yml")) + sorted(LEADS.glob("*.yaml"))
    seen, errors = {}, []
    for path in files:
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as exc:
            errors.append(f"{path.relative_to(ROOT)}: invalid YAML: {exc}")
            continue
        if not isinstance(data, dict):
            errors.append(f"{path.relative_to(ROOT)}: expected a YAML mapping")
            continue
        for key in REQUIRED:
            if key not in data or data[key] in (None, "", []):
                errors.append(f"{path.relative_to(ROOT)}: missing required field {key}")
        lead_id = str(data.get("id", "")).strip()
        if lead_id in seen and lead_id:
            errors.append(f"{path.relative_to(ROOT)}: duplicate id {lead_id} (also {seen[lead_id]})")
        if lead_id:
            seen[lead_id] = str(path.relative_to(ROOT))
        if data.get("status") not in STATUSES:
            errors.append(f"{path.relative_to(ROOT)}: invalid status {data.get('status')!r}")
        focus = data.get("focus") or []
        if isinstance(focus, str):
            focus = [focus]
        for item in focus:
            if item not in focus_ids:
                errors.append(f"{path.relative_to(ROOT)}: unknown focus id {item!r}")
        urls = data.get("source_urls") or []
        if isinstance(urls, str):
            urls = [urls]
        if not all(isinstance(url, str) and url.startswith(("https://", "http://")) for url in urls):
            errors.append(f"{path.relative_to(ROOT)}: source_urls must contain absolute HTTP(S) URLs")
        if data.get("status") == "published" and not (data.get("catalogue_number") and data.get("published_url")):
            errors.append(f"{path.relative_to(ROOT)}: published leads need catalogue_number and published_url")
    print(f"INBOX LEADS: {len(files)}; UNIQUE IDS: {len(seen)}")
    if errors:
        print("INBOX VALIDATION FAILED:")
        for error in errors: print(" - " + error)
        return 1
    print("INBOX VALIDATION PASSED. No publication was performed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
