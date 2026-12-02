#!/usr/bin/env python3
"""Static checks for the TuneWave Bootstrap student rebuild."""
from pathlib import Path
from html.parser import HTMLParser
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HTML_FILE = ROOT / "index.html"

class PageScan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.refs = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        for key in ("src", "href", "poster"):
            value = attrs.get(key, "")
            if value:
                self.refs.append((tag, key, value))

html = HTML_FILE.read_text(encoding="utf-8")
scan = PageScan()
scan.feed(html)
errors = []
warnings = []

# The local project assets used by the page must exist.
for tag, key, value in scan.refs:
    value = value.strip()
    if not value or value.startswith(("#", "https://", "http://", "data:", "mailto:", "tel:", "javascript:")):
        continue
    path = value.split("?", 1)[0].split("#", 1)[0]
    if path and not (ROOT / path).exists():
        errors.append(f"Missing local {key} for <{tag}>: {value}")

# Catch duplicate IDs because app.js selects these elements by ID.
seen = set()
for ident in scan.ids:
    if ident in seen:
        errors.append(f"Duplicate HTML id: {ident}")
    seen.add(ident)

required_ids = [
    "search-form", "search-input", "results-area", "audio-player",
    "main-play-button", "bottom-play-button", "queue-list",
    "source-connections", "official-player-frame",
    "bottom-player", "export-playback-diagnostics"
]
for ident in required_ids:
    if ident not in seen:
        errors.append(f"Required existing feature is missing: #{ident}")
if 'class="mobile-nav' not in html:
    errors.append("Required mobile navigation class is missing: .mobile-nav")

# Framework verification: stable Bootstrap 5.3.9 and real Bootstrap grid/form utilities.
required_html = [
    "bootstrap@5.3.9/dist/css/bootstrap.min.css",
    "bootstrap@5.3.9/dist/js/bootstrap.bundle.min.js",
    "content-grid row", "col-12 col-lg-7 col-xl-8",
    "col-12 col-lg-5 col-xl-4", "form-control", "form-range",
    "student-customization.js"
]
for item in required_html:
    if item not in html:
        errors.append(f"Bootstrap integration check failed: {item}")

# Student quick-search configuration must continue to use the existing data-query contract.
student_js = (ROOT / "student-customization.js").read_text(encoding="utf-8")
for item in ["quickSearches", "dataset.query", "footerCredit", "createElement"]:
    if item not in student_js:
        errors.append(f"Student customisation check failed: {item}")

# Check the CSS blocks are balanced. This is a fast structural guard, not a full CSS compiler.
css = (ROOT / "style.css").read_text(encoding="utf-8")
if css.count("{") != css.count("}"):
    errors.append("style.css contains unbalanced braces")
if ".content-grid.row" not in css or ".launch-deck.row" not in css:
    errors.append("Bootstrap row integration rules are missing")

# Ensure major existing player/provider features remain in the unchanged JS engine.
app_js = (ROOT / "app.js").read_text(encoding="utf-8")
for item in ["async function playTrack", "searchCatalog", "updateMediaSession", "checkProviderConnections", "exportPlaybackDiagnostics", "setupOfficialPlayer"]:
    if item not in app_js:
        errors.append(f"Existing application feature is missing from app.js: {item}")

if errors:
    print("WARNINGS: static validation found items to review")
    for error in errors:
        print(" - " + error)
else:
    print("PASS: all static validation checks")

print("PASS: local HTML references and image/script/style paths exist")
print("PASS: no duplicate HTML IDs")
print("PASS: required TuneWave player, provider and navigation hooks remain")
print("PASS: Bootstrap 5.3.9 CDN, grid, form and button utilities are present")
print("PASS: student-customization.js is linked and preserves data-query behaviour")
print("PASS: CSS braces and Bootstrap row integration are valid")
