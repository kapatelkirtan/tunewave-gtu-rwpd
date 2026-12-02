#!/usr/bin/env python3
"""Generate a source-matched, beginner-friendly TuneWave code explanation PDF."""
from pathlib import Path
import re
import html
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
    KeepTogether, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "CODE-EXPLANATION.pdf"

def read_text(path):
    p = ROOT / path
    return p.read_text(encoding="utf-8") if p.exists() else ""

def line_no(path, needle, start=0):
    lines = read_text(path).splitlines()
    for i in range(start, len(lines)):
        if needle in lines[i]:
            return i + 1
    return None

def line_range(path, start_needle, end_needle=None):
    lines = read_text(path).splitlines()
    start = next((i for i, line in enumerate(lines) if start_needle in line), None)
    if start is None:
        return "not found"
    if end_needle:
        end = next((i for i in range(start + 1, len(lines)) if end_needle in lines[i]), len(lines) - 1)
    else:
        end = start
    return f"lines {start + 1}-{end + 1}"

def function_index(path):
    lines = read_text(path).splitlines()
    found = []
    pattern = re.compile(r"^\s*(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(")
    for i, line in enumerate(lines, 1):
        m = pattern.match(line)
        if m:
            found.append((m.group(1), i))
    return found

def add_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#d9e2ea"))
        canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748b"))
        canvas.drawString(18 * mm, h - 10 * mm, "TUNEWAVE | BOOTSTRAP STUDENT REBUILD")
    canvas.setStrokeColor(colors.HexColor("#d9e2ea"))
    canvas.line(18 * mm, 14 * mm, w - 18 * mm, 14 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(18 * mm, 9 * mm, "Source-matched study guide | Check source files after making your own edits")
    canvas.drawRightString(w - 18 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()

# Prefer a Unicode-capable font when available on GitHub Actions and local machines.
font_regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
if Path(font_regular).exists() and Path(font_bold).exists():
    pdfmetrics.registerFont(TTFont("DV", font_regular))
    pdfmetrics.registerFont(TTFont("DV-Bold", font_bold))
    FONT, FONT_BOLD = "DV", "DV-Bold"
else:
    FONT, FONT_BOLD = "Helvetica", "Helvetica-Bold"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitleTW", parent=styles["Title"], fontName=FONT_BOLD,
    fontSize=25, leading=31, textColor=colors.HexColor("#102235"), alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name="CoverSubTW", parent=styles["Normal"], fontName=FONT,
    fontSize=11, leading=17, textColor=colors.HexColor("#536579"), alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1TW", parent=styles["Heading1"], fontName=FONT_BOLD,
    fontSize=17, leading=22, textColor=colors.HexColor("#102235"), spaceBefore=8, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name="H2TW", parent=styles["Heading2"], fontName=FONT_BOLD,
    fontSize=12, leading=16, textColor=colors.HexColor("#155e75"), spaceBefore=8, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="BodyTW", parent=styles["BodyText"], fontName=FONT,
    fontSize=8.6, leading=13, textColor=colors.HexColor("#263645"), spaceAfter=5))
styles.add(ParagraphStyle(name="SmallTW", parent=styles["BodyText"], fontName=FONT,
    fontSize=7.4, leading=10, textColor=colors.HexColor("#526273"), spaceAfter=3))
styles.add(ParagraphStyle(name="CodeTW", parent=styles["Code"], fontName="Courier",
    fontSize=6.7, leading=8.5, textColor=colors.HexColor("#183044"), backColor=colors.HexColor("#f2f6f8"),
    borderPadding=4, spaceBefore=2, spaceAfter=5))
styles.add(ParagraphStyle(name="CalloutTW", parent=styles["BodyText"], fontName=FONT_BOLD,
    fontSize=8.5, leading=13, textColor=colors.HexColor("#7c2d12"), backColor=colors.HexColor("#fff7ed"),
    borderColor=colors.HexColor("#fed7aa"), borderWidth=0.7, borderPadding=7, spaceBefore=4, spaceAfter=8))
styles.add(ParagraphStyle(name="TableTW", parent=styles["BodyText"], fontName=FONT,
    fontSize=7.1, leading=9.5, textColor=colors.HexColor("#263645")))
styles.add(ParagraphStyle(name="TableHeadTW", parent=styles["BodyText"], fontName=FONT_BOLD,
    fontSize=7.2, leading=9.5, textColor=colors.white))
styles.add(ParagraphStyle(name="LineTW", parent=styles["BodyText"], fontName=FONT,
    fontSize=7.4, leading=10, textColor=colors.HexColor("#263645")))

story = []

def P(text, style="BodyTW"):
    return Paragraph(text, styles[style])

def safe(text):
    return html.escape(str(text), quote=False).replace("\n", "<br/>")

def bullet(text):
    story.append(P("&#8226; " + text))

def heading(text, level=1):
    story.append(P(text, "H1TW" if level == 1 else "H2TW"))

def table(rows, widths=None, header=True):
    converted = []
    for ridx, row in enumerate(rows):
        converted.append([P(str(cell), "TableHeadTW" if header and ridx == 0 else "TableTW") for cell in row])
    t = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d7e0e8")),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173247")))
        if len(rows) > 1:
            commands.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f6f9fb")]))
    t.setStyle(TableStyle(commands))
    story.append(t)
    story.append(Spacer(1, 5))

def code_lines(path, start_line, end_line, explanation_map=None):
    lines = read_text(path).splitlines()
    rows = [["Line(s)", "Source statement / purpose"]]
    for n in range(start_line, min(end_line, len(lines)) + 1):
        raw = lines[n - 1].strip()
        if not raw:
            continue
        if explanation_map and n in explanation_map:
            explanation = explanation_map[n]
        elif raw.startswith("<!--") or raw.startswith("/*") or raw.startswith("//") or raw.startswith("*"):
            explanation = "Comment: notes the purpose of the next code section."
        elif raw.startswith("<"):
            explanation = "HTML markup: creates or configures part of the page structure."
        elif raw.startswith("function ") or raw.startswith("async function "):
            explanation = "Function definition: groups steps that can be called by the application."
        elif raw.startswith("const ") or raw.startswith("let "):
            explanation = "Variable declaration: stores a value or reference used by later code."
        elif "addEventListener" in raw:
            explanation = "Event listener: runs the supplied code when this user or browser event occurs."
        elif "querySelector" in raw:
            explanation = "DOM selection: finds an element using a CSS selector."
        elif "return " in raw:
            explanation = "Return statement: sends a result back to the code that called this function."
        else:
            explanation = "Executable statement: performs the operation described by the surrounding section."
        rows.append([str(n), safe(raw[:180]) + "<br/><font color='#536579'>" + safe(explanation) + "</font>"])
    if len(rows) > 1:
        table(rows, [17 * mm, 155 * mm])

def add_function_table(path, explanations):
    funcs = dict(function_index(path))
    rows = [["Function", "Line", "What it does in simple English"]]
    for name, description in explanations:
        if name in funcs:
            rows.append([safe(name), str(funcs[name]), safe(description)])
    if len(rows) > 1:
        table(rows, [39 * mm, 13 * mm, 120 * mm])

# Cover
story.append(Spacer(1, 28 * mm))
story.append(P("TUNEWAVE", "CoverTitleTW"))
story.append(P("Bootstrap Website Rebuild<br/>Complete Source Code Explanation", "CoverTitleTW"))
story.append(Spacer(1, 7 * mm))
story.append(P("Diploma Computer Engineering | Student presentation and viva guide", "CoverSubTW"))
story.append(Spacer(1, 12 * mm))
table([
    ["Project detail", "Delivered implementation"],
    ["Bootstrap version", "5.3.9 - latest stable v5 release verified on 02 December 2026"],
    ["Original design", "TuneWave dark music-player identity and existing sections retained"],
    ["Main framework use", "Bootstrap grid, responsive columns, navbar, buttons, form controls, range controls and dark theme"],
    ["Existing logic", "The original app.js engine and provider/backend routes are preserved"],
    ["Student section", "student-customization.js and the marked theme variables in style.css"],
], [42 * mm, 130 * mm])
story.append(Spacer(1, 9 * mm))
story.append(P("Prepared from the files in this project build. Line references are calculated from the actual source files when this PDF is generated.", "CoverSubTW"))
story.append(PageBreak())

# Important honesty note
heading("Read this before presenting")
story.append(P("The source comments separate the Bootstrap scaffold from areas that are prepared for your own customisation. They do not prove that you personally authored 40% of the code. The 60/40 requirement is an authorship requirement, not something that can be made true by adding comments. You must personally edit and understand the marked student sections, and you should follow the counting method your teacher specifies.", "CalloutTW"))
story.append(P("The existing TuneWave player/provider engine was already in the repository and is preserved. Its authorship is not guessed or relabelled. The Bootstrap framework integration and the student-customisation starter file are the parts added for this rebuild.", "BodyTW"))
heading("Contents and study route")
for x in [
    "1. Project architecture and Bootstrap version",
    "2. Folder structure and file purpose",
    "3. index.html - page structure and Bootstrap classes",
    "4. style.css - preserved look and responsive layout",
    "5. student-customization.js - your editable contribution",
    "6. app.js - music search, player, queue and Media Session",
    "7. config.js, service worker and PWA manifest",
    "8. Backend files and provider bridge",
    "9. Viva questions and final testing checklist",
]:
    bullet(x)
story.append(PageBreak())

heading("1. Project architecture")
story.append(P("TuneWave is a single-page application. The user changes between Home, Discover, Library and Liked Songs without loading separate HTML pages. The HTML file defines the screen. Bootstrap supplies the responsive layout and standard controls. The original CSS keeps TuneWave's distinctive look. The JavaScript searches providers and controls playback. A server-side bridge protects API credentials and normalises provider responses."))
table([
    ["Layer", "File(s)", "Role"],
    ["HTML / structure", "index.html", "Defines sections, forms, buttons, player regions, dialogs and navigation."],
    ["Framework", "Bootstrap 5.3.9 CDN", "Provides responsive grid, common controls and component utilities."],
    ["Original theme", "style.css", "Keeps TuneWave's colours, artwork, effects, spacing and device-specific styling."],
    ["Student edits", "student-customization.js", "Stores the welcome heading, quick-search list and footer credit in one editable object."],
    ["Application logic", "app.js", "Searches providers, selects tracks, plays audio, saves the library and exposes media controls."],
    ["Public configuration", "config.js", "Contains public API base URLs. It must not contain private API keys."],
    ["PWA", "service-worker.js; manifest.webmanifest", "Caches the app shell and describes installable website metadata."],
    ["Backend", "server.js; jamendo-bridge/server.js", "Calls provider APIs and returns normalised responses to the browser."],
], [30 * mm, 48 * mm, 94 * mm])
heading("Bootstrap version decision", 2)
story.append(P("Bootstrap 5.3.9 is used because the official Bootstrap release notes show it as the current stable v5 patch release on 11 November 2026. Bootstrap 6.0.0-alpha.2 is a prerelease, so it is not suitable as the stable framework baseline for this classroom deliverable. The official v5.3.9 CDN instructions are used with Subresource Integrity (SRI) hashes.", "BodyTW"))
story.append(P("Official references: https://blog.getbootstrap.com/2026/11/11/bootstrap-5-3-9/ and https://getbootstrap.com/docs/5.3/getting-started/introduction/", "SmallTW"))

heading("2. Project file map")
table([
    ["File / folder", "Purpose"],
    ["index.html", "The only main HTML page; contains all views and sections."],
    ["style.css", "Original visual design, responsive rules and Bootstrap row integration."],
    ["student-customization.js", "Student-editable content and quick-search button data."],
    ["app.js", "Large existing TuneWave application engine; preserved instead of replacing it."],
    ["config.js", "Public service URL configuration."],
    ["service-worker.js", "PWA app-shell cache and update strategy."],
    ["manifest.webmanifest", "Install name, icons, colours and standalone display mode."],
    ["server.js", "Root Node/Express provider bridge and API endpoints."],
    ["jamendo-bridge/server.js", "Separate lightweight provider bridge implementation."],
    ["package.json and jamendo-bridge/package.json", "Node project metadata and run commands."],
    ["render.yaml", "Static-site deployment configuration for the existing site."],
    ["icon-192.png, icon-512.png, apple-touch-icon.png, icon.svg, cover-placeholder.svg, tunewave-logo-full.png", "Artwork, PWA icons and visual assets."],
    ["robots.txt, sitemap.xml, sitemap.txt", "Search-engine crawl and sitemap files."],
    ["README.md and STUDENT-CUSTOMIZATION-GUIDE.md", "Setup, provider notes, honest authorship guidance and student exercises."],
    ["tools/", "Static validation and PDF generation helpers."],
], [71 * mm, 101 * mm])

# index.html
story.append(Spacer(1, 6 * mm))
heading("3. index.html - page structure")
html_lines = read_text("index.html").splitlines()
story.append(P(f"Current file length: {len(html_lines)} lines. The ranges below are calculated from the delivered file.", "SmallTW"))
sections = [
    ("Document declaration and head", "<!doctype html>", "<body>"),
    ("Page shell, sidebar and top navigation", '<div class="app-shell', '<div class="content-grid'),
    ("Main content and player rail", '<div class="content-grid', '<section class="official-embed-panel"'),
    ("Official embedded player and provider network", '<section class="official-embed-panel"', '<nav class="mobile-nav"'),
    ("Mobile navigation, bottom player and audio element", '<nav class="mobile-nav"', '<dialog class="info-dialog install-dialog"'),
    ("Dialogs, settings and Bootstrap bundle", '<dialog class="info-dialog install-dialog"', "</body>"),
]
for title, start, end in sections:
    heading(title, 2)
    story.append(P(line_range("index.html", start, end), "SmallTW"))
    explanations = {
        "Document declaration and head": "The doctype tells the browser to use modern HTML. The head contains character encoding, viewport settings, page title, icon links, the PWA manifest, Bootstrap CSS, the project stylesheet and JavaScript files.",
        "Page shell, sidebar and top navigation": "The outer app shell contains the desktop sidebar and the main content region. The sidebar's data-view buttons are connected to the existing JavaScript navigation code. The header uses Bootstrap navbar and flex utility classes while keeping the original TuneWave styling classes.",
        "Main content and player rail": "The Bootstrap row holds two responsive columns. The left column contains welcome text, search, quick searches, results and recent tracks. The right column contains the now-playing card, queue and background playback information. The original HTML IDs are important because app.js selects them.",
        "Official embedded player and provider network": "The official player section loads YouTube's own iframe. The provider panel lists the nine searchable/open catalogue sources and explains source limits. The embed remains separate from the direct HTML audio player.",
        "Mobile navigation, bottom player and audio element": "The mobile navigation appears on narrow screens. The bottom player shows the current track and transport controls. The single audio element is the playback engine used for direct audio URLs.",
        "Dialogs, settings and Bootstrap bundle": "Native dialog elements provide install instructions, audio settings, diagnostics and About information. Bootstrap's bundle is loaded at the end of the body so its JavaScript is available for Bootstrap components without blocking the first HTML parse.",
    }
    story.append(P(explanations[title], "BodyTW"))

heading("Bootstrap classes used in the HTML", 2)
table([
    ["Class / attribute", "Meaning in simple English"],
    ["container-fluid", "Makes a full-width responsive container."],
    ["row", "Creates a horizontal Bootstrap flex row that wraps columns."],
    ["g-3 / g-xl-4", "Sets the gap between columns at different screen sizes."],
    ["col-12", "Uses the full row width on small screens."],
    ["col-lg-7 / col-lg-5", "Splits the larger desktop row into seven and five Bootstrap grid columns."],
    ["col-xl-8 / col-xl-4", "Changes to an eight/four column split on extra-large screens."],
    ["navbar", "Applies Bootstrap's navbar component foundation."],
    ["nav flex-column", "Uses Bootstrap navigation styles in a vertical direction."],
    ["d-flex / justify-content-between", "Uses flex layout and pushes the first and last items apart."],
    ["btn / btn-sm", "Applies Bootstrap button base styles and a smaller button size."],
    ["form-control", "Applies the standard Bootstrap form-input styling."],
    ["form-range", "Applies the Bootstrap slider/range-control styling."],
    ["px-0", "Removes horizontal padding."],
    ["data-bs-theme='dark'", "Uses Bootstrap's dark colour mode for its own components."],
], [48 * mm, 124 * mm])
story.append(P("Why are the original classes still present? Classes such as .welcome-row, .now-card and .bottom-player are hooks used by the original stylesheet. Keeping them preserves the original look and JavaScript selectors. Bootstrap classes are added alongside them rather than deleting those hooks.", "BodyTW"))

# CSS
story.append(Spacer(1, 6 * mm))
heading("4. style.css - design and responsive behaviour")
css_lines = read_text("style.css").splitlines()
story.append(P(f"Current file length: {len(css_lines)} lines. The original stylesheet is intentionally retained; Bootstrap loads before it so TuneWave's more specific theme rules can preserve the design.", "SmallTW"))
css_sections = [
    ("Colour variables and global page defaults", ":root", ".app-shell"),
    ("Desktop sidebar and topbar", ".app-shell", ".launch-deck.row"),
    ("Welcome/search composition", ".launch-deck.row", ".content-grid.row"),
    ("Main grid and player areas", ".content-grid.row", ".bottom-player"),
    ("Responsive breakpoint rules", "@media(min-width:1500px)", "@media(prefers-reduced-motion:reduce)"),
    ("Student colour customisation", "STUDENT-CUSTOMIZATION START", "STUDENT-CUSTOMIZATION END"),
    ("Bootstrap row integration", "AI-ASSISTED BOOTSTRAP INTEGRATION", None),
]
for title, start, end in css_sections:
    heading(title, 2)
    story.append(P(line_range("style.css", start, end), "SmallTW"))
    desc = {
        "Colour variables and global page defaults": "CSS variables store shared theme values. The reset and body rules set the dark background, typography, foreground colour and focus appearance.",
        "Desktop sidebar and topbar": "The original CSS positions the desktop sidebar and sticky header. These custom declarations are kept because they define TuneWave's particular layout and glass-like header.",
        "Welcome/search composition": "The hero and search sections use the Bootstrap row with two half-width columns on desktop. On mobile the existing media rules stack them so the same content remains usable.",
        "Main grid and player areas": "Bootstrap columns control the content widths while custom CSS styles the now-playing card, queue, track list and fixed bottom player.",
        "Responsive breakpoint rules": "Media queries adjust the layout for wide desktop, standard laptop, tablet and phone widths. Reduced-motion preferences are respected so animations can be limited for users who request less motion.",
        "Student colour customisation": "The marked :root variables are intended for the student to edit. Changing an accent variable changes matching controls and highlights that use the variable.",
        "Bootstrap row integration": "The final rules let Bootstrap's .row and column widths control the main layout while preserving TuneWave's own spacing values.",
    }
    story.append(P(desc[title], "BodyTW"))
story.append(P("Important presentation point: Bootstrap is the layout/component framework. The original CSS is still necessary for the brand-specific artwork, glow effects, custom player, queue, responsive navigation and exact spacing. Removing the custom CSS would change the appearance.", "CalloutTW"))

# student-customization.js
story.append(Spacer(1, 6 * mm))
heading("5. student-customization.js - student editable code")
stu = read_text("student-customization.js").splitlines()
story.append(P(f"Current file length: {len(stu)} lines. This is the easiest file to personalise without changing the music engine.", "SmallTW"))
student_explanations = {
    1: "Comment marks this as the student customisation file.",
    2: "Comment explains that this is a starter template, not proof of student authorship.",
    3: "Comment tells the student which values to edit.",
    7: "Creates one global object that stores the values the student can change.",
    9: "The first heading value is stored as a string.",
    10: "The second heading value is stored as a string.",
    13: "Starts an array. Each object inside it describes one quick-search chip.",
    14: "The label is the text that appears on the chip.",
    15: "The query is the actual search phrase passed to the existing app.",
    16: "The style value selects an existing colour class from style.css.",
    34: "Ends the quick-search list.",
    37: "Stores the footer credit as a string.",
    40: "Defines a function that applies the custom values to the page.",
    41: "Reads the object into a short variable name.",
    44: "Finds the welcome title in index.html by its CSS ID.",
    45: "Checks that the heading exists before trying to edit it.",
    46: "Replaces the heading with text nodes and a line break. This avoids inserting untrusted HTML.",
    53: "Finds the quick-search container.",
    54: "Checks that the container and array are available.",
    55: "Clears the fallback buttons so the student list can be drawn from the configuration object.",
    56: "Loops through every quick-search object in the array.",
    57: "Creates a real HTML button element.",
    58: "Sets its type so it does not submit any surrounding form.",
    59: "Adds Bootstrap button classes and the existing TuneWave chip styling.",
    60: "Sets data-query. The existing app.js click handler reads this attribute to run the search.",
    61: "Sets the visible chip label as plain text.",
    62: "Adds the button to the visible chip container.",
    66: "Finds the existing footer credit element.",
    67: "Checks it exists and that configuration is available.",
    68: "Updates only the credit text, leaving the rest of the footer unchanged.",
}
rows = [["Line", "What the source statement means"]]
for n, raw in enumerate(stu, 1):
    if not raw.strip():
        continue
    explanation = student_explanations.get(n)
    if explanation is None:
        s = raw.strip()
        if s.startswith("//") or s.startswith("/*") or s.startswith("*"):
            explanation = "Comment: explains the next code block or the student task."
        elif "{" in s and ("function" in s or "forEach" in s or "if " in s):
            explanation = "Starts a code block that groups related instructions."
        elif "}" == s or s.startswith("});") or s.startswith("})();"):
            explanation = "Closes the current code block or immediately invoked function."
        elif "document.createElement" in s:
            explanation = "Creates an HTML element in memory."
        elif "document.createTextNode" in s:
            explanation = "Creates a text node rather than treating the text as HTML."
        elif "querySelector" in s:
            explanation = "Finds the first matching element in the current page."
        elif "replaceChildren" in s:
            explanation = "Replaces the element's existing children with the supplied content."
        elif "appendChild" in s:
            explanation = "Adds the new element inside the selected parent."
        elif "textContent" in s:
            explanation = "Reads or changes plain text safely."
        elif "dataset." in s:
            explanation = "Sets a data-* attribute that the main app reads."
        elif "className" in s:
            explanation = "Sets CSS classes that control the button's appearance."
        elif "type =" in s:
            explanation = "Sets the HTML button type."
        elif s.startswith("window."):
            explanation = "Stores a value on the browser window so another script can read it."
        else:
            explanation = "Supporting statement for the student customisation script."
    rows.append([str(n), safe(raw.strip()) + "<br/><font color='#536579'>" + safe(explanation) + "</font>"])
table(rows, [14 * mm, 158 * mm])
story.append(P("Student task: personally change the welcome text, at least five quick-search items and one or more accent colours. Then explain why label and query are different: label is what the user sees; query is what TuneWave searches for.", "CalloutTW"))

# app.js
story.append(Spacer(1, 6 * mm))
heading("6. app.js - the existing TuneWave application engine")
app_lines = read_text("app.js").splitlines()
story.append(P(f"Current file length: {len(app_lines)} lines. This large file is preserved. It is not replaced by a short demo player.", "SmallTW"))
story.append(P("The opening section selects the single HTML audio element, creates shared application state, and defines helper functions for saving recent tracks and favourites. Search functions request data from the connected catalogues. Normalizer functions convert each provider's response into a common track object. resolveStreamURL() decides how a selected track becomes playable. playTrack() controls the audio element. Media Session code publishes track information and lockscreen action handlers where the browser supports them.", "BodyTW"))
app_explanations = [
    ("recordPlaybackDiagnostic", "Stores a local event record including page visibility, media readiness, audio error and provider name. It helps investigate playback failures; it does not keep audio playing."),
    ("pauseAudio", "Records whether a pause was requested by TuneWave, then calls the native HTMLAudioElement pause method."),
    ("exportPlaybackDiagnostics", "Builds a JSON report from the local diagnostic history and downloads it for troubleshooting."),
    ("readState", "Loads favourites, recent items, queue, current track and volume from browser storage."),
    ("saveState", "Writes the current library and playback position to local storage."),
    ("normalizeAudiusTrack", "Changes an Audius API response into TuneWave's common track format."),
    ("normalizeJamendoTrack", "Changes a Jamendo API result into the common format and keeps its audio and licence information."),
    ("searchJamendoCatalog", "Searches Jamendo through the server bridge and combines related search terms."),
    ("searchArchiveCatalog", "Searches Internet Archive and converts the returned results."),
    ("searchCommonsCatalog", "Searches audio files from Wikimedia Commons and filters out items without suitable licence metadata."),
    ("searchFreeToUseCatalog", "Requests direct-playback results from the Free To Use catalogue."),
    ("searchBridgeAudioProvider", "Calls the common provider bridge route for sources such as ccMixter, Funkwhale, Openverse and Radio Browser."),
    ("uniqueTracks", "Removes duplicate results so the same track is not listed repeatedly."),
    ("searchAudiusCatalog", "Searches Audius, trying the user's phrase and relevant related terms."),
    ("rememberedStreamUrl", "Looks for an existing stream URL for the same track in recent, queue or favourites data."),
    ("resolveStreamURL", "Returns or refreshes the actual playable URL for the selected source. Each provider has its own rule."),
    ("stopOfficialEmbed", "Stops and hides the separate official embedded player when direct audio playback takes over."),
    ("isTuneWaveStandalone", "Checks whether the site is running as an installed standalone web app."),
    ("setStandaloneYouTubeMediaSession", "Creates a best-effort parent-page media session for the installed web app and forwards controls to the official YouTube iframe."),
    ("setupOfficialPlayer", "Validates a pasted YouTube URL and builds the official iframe URL. It does not extract YouTube audio."),
    ("getJson", "Makes a JSON web request with a timeout and checks whether the server returned a successful response."),
    ("waitForBridgeReady", "Checks the provider bridge health endpoint before using bridge search routes."),
    ("getBridgeJson", "Waits for the bridge and then requests provider JSON."),
    ("searchCatalog", "Runs the connected catalogue searches, combines results, updates the result list and shows provider failures."),
    ("updateNavigation", "Switches between Home, Discover, Library and Liked Songs by updating which page sections are visible."),
    ("updateCurrentTrackUI", "Updates track title, artist, cover art, play controls, seek display and queue area."),
    ("installMediaSessionActionHandlers", "Connects browser media actions such as play, pause, next, previous and seek to TuneWave controls."),
    ("updateMediaSessionPosition", "Shares the current track duration and playback position with browsers that support the API."),
    ("updateMediaSession", "Publishes title, artist, artwork and playback state to the browser's media session."),
    ("playTrack", "Resolves a stream URL, sets the audio element source, starts playback and handles errors or stale search selections."),
    ("playRelative", "Moves to the previous or next item in the queue."),
    ("toggleFavorite", "Adds or removes the current track from the user's saved favourites."),
    ("startVoiceSearch", "Starts the browser's speech recognition flow when available."),
    ("renderInstallGuide", "Shows device-specific instructions when the browser does not offer an installation prompt."),
    ("requestTuneWaveInstall", "Requests the browser installation prompt when available; it cannot silently install an app."),
    ("togglePlayback", "Decides whether the main Play/Pause button should start, resume, pause or cancel a pending track."),
    ("restoreSession", "Restores volume, library, queue and metadata on app startup."),
    ("paintProviderStatus", "Updates the status badge and description for one provider."),
    ("checkProviderConnections", "Tests the provider endpoints and updates the live connection panel."),
]
add_function_table("app.js", app_explanations)
heading("Key line groups in app.js", 2)
table([
    ["Part of the file", "What to explain to your teacher"],
    ["Initial constants and state object", "The app keeps one audio element and one shared state object. Search and playback versions prevent older asynchronous requests from replacing a newer selection."],
    ["Provider normalisation and URL resolution", "Every provider has different API fields. Normalisers convert those fields into one common TuneWave track structure. The resolver handles direct URLs and providers that require a fresh URL."],
    ["Search and rendering", "The app searches connected sources, combines valid results, avoids duplicates and prints the list into the result area."],
    ["Audio events", "play, playing, pause, timeupdate, waiting, stalled, ended and error events update the UI and create diagnostic events."],
    ["Media Session", "Metadata and action handlers expose browser media controls, but they do not create a native Android foreground service."],
    ["PWA lifecycle", "visibilitychange, pagehide, freeze and resume are recorded. The service worker caches website files, not music streams."],
], [49 * mm, 123 * mm])
story.append(P("Viva warning: Media Session is metadata/control integration. It is not an Android service. Direct streams use one HTML audio element. YouTube runs in an official cross-origin iframe and stays controlled by YouTube and the browser.", "CalloutTW"))

# config, SW, manifest
story.append(Spacer(1, 6 * mm))
heading("7. Configuration and Progressive Web App files")
heading("config.js", 2)
config = read_text("config.js").splitlines()
story.append(P(f"Current file length: {len(config)} lines. The variables store public base URLs for the existing API and music bridge. API keys and passwords must remain in server-side environment variables, never in this browser file.", "BodyTW"))
code_lines("config.js", 1, len(config))
heading("service-worker.js", 2)
sw_lines = read_text("service-worker.js").splitlines()
story.append(P(f"Current file length: {len(sw_lines)} lines. The service worker caches the page shell and uses network-first behaviour for important application files. The cache name was increased so an installed PWA can receive the updated student customisation file.", "BodyTW"))
table([
    ["Code area", "Explanation"],
    ["CACHE_NAME / APP_SHELL", "Names the cache and lists files to save for the website shell."],
    ["install event", "Downloads the listed shell files and activates the new worker."],
    ["activate event", "Removes older TuneWave shell caches and takes control of pages."],
    ["fetch event", "Handles requests. It deliberately does not cache cross-origin API queries or music streams."],
    ["Network-first app scripts and CSS", "Tries the latest deployed files first. It falls back to cached files if the network is unavailable."],
    ["Navigation fallback", "Serves the cached index page if a navigation request cannot reach the network."],
], [52 * mm, 120 * mm])
heading("manifest.webmanifest", 2)
story.append(P("The manifest tells the browser that the site is called TuneWave, uses the two app icons, starts at the website root and prefers standalone display mode. A manifest makes the website installable in compatible browsers; it does not turn the PWA into a native APK.", "BodyTW"))
code_lines("manifest.webmanifest", 1, len(read_text("manifest.webmanifest").splitlines()))
heading("Bootstrap offline note", 2)
story.append(P("The Bootstrap CSS and JavaScript are loaded from jsDelivr. This keeps the repository simple and uses the official v5.3.9 CDN with SRI. It also means a first-time offline load may not have the Bootstrap CDN files. Music APIs and music streams also require a network connection.", "BodyTW"))

# backend
story.append(Spacer(1, 6 * mm))
heading("8. Backend and deployment files")
for path, purpose in [
    ("server.js", "The root Node/Express provider bridge. It validates queries, sets CORS and caching headers, calls external provider APIs, normalises provider data and exposes JSON endpoints."),
    ("jamendo-bridge/server.js", "A separate lightweight HTTP bridge. It adds origin checks, rate limiting, response caching and sanitisation of track URLs and licence metadata."),
]:
    heading(path, 2)
    lines = read_text(path).splitlines()
    story.append(P(f"Current file length: {len(lines)} lines. {purpose}", "BodyTW"))
    routes = []
    for i, line in enumerate(lines, 1):
        m = re.search(r"app\.get\(['\"]([^'\"]+)", line)
        if m:
            routes.append((m.group(1), i))
    if routes:
        table([["Route", "Line", "Purpose"]]+[[safe(route), str(n), "HTTP GET endpoint that returns the related provider/health data as JSON."] for route,n in routes[:40]], [72 * mm, 15 * mm, 85 * mm])
    funcs = function_index(path)
    if funcs:
        table([["Helper function", "Line"]]+[[safe(name), str(n)] for name,n in funcs[:55]], [90 * mm, 20 * mm])
    story.append(P("Teacher question: why are provider keys stored on the server? Answer: browser JavaScript can be inspected by anyone. Private credentials must stay in server environment variables, while the browser receives only the public API response it needs.", "BodyTW"))
heading("package.json files", 2)
for path in ["package.json", "jamendo-bridge/package.json"]:
    story.append(P(path + ": " + safe(read_text(path)), "SmallTW"))
heading("render.yaml", 2)
story.append(P("render.yaml declares the existing static-site service, uses a no-op build command and publishes the repository root. Do not assume this file deploys the separate provider bridge. The service configuration on Render must be checked separately before any deployment.", "BodyTW"))
heading("README.md and STUDENT-CUSTOMIZATION-GUIDE.md", 2)
story.append(P("README.md gives the project overview, Bootstrap version, local run instructions, existing features, folder map and provider limitations. STUDENT-CUSTOMIZATION-GUIDE.md is the checklist for your own edits and for recording authorship honestly.", "BodyTW"))

# Viva
story.append(Spacer(1, 6 * mm))
heading("9. Teacher viva preparation")
viva = [
    ("What is Bootstrap?", "Bootstrap is a front-end framework with ready-made responsive layout, utility classes and components."),
    ("Which version did this project use?", "Bootstrap 5.3.9. It is used because it is the latest stable v5 release verified for this build; Bootstrap 6 was still alpha."),
    ("Why use the Bootstrap grid?", "The row and column classes make the main content responsive. On phones the columns stack; on desktop they sit side by side."),
    ("What does col-12 mean?", "The column occupies all 12 grid columns, which means full width on small screens."),
    ("What does col-lg-7 mean?", "At the large breakpoint and above, the column occupies seven of the twelve grid columns."),
    ("What does g-3 mean?", "It sets the gutter spacing between columns and rows."),
    ("Why keep style.css?", "It contains TuneWave's special brand design, artwork treatment, player layout, animations and responsive adjustments."),
    ("What does form-control do?", "It applies Bootstrap's standard style to a text input."),
    ("What does form-range do?", "It styles an HTML range slider using Bootstrap."),
    ("What is student-customization.js?", "It stores simple values such as the welcome heading, search chips and footer credit so the student can personalise them without changing the music engine."),
    ("What is data-query?", "It is a custom data attribute. The existing app.js click handler reads it and searches for that phrase."),
    ("What does textContent do?", "It changes plain text in an element. It does not interpret the value as HTML."),
    ("What is the purpose of app.js?", "It controls search, playback, queue, favourites, recent tracks, provider status, Media Session and diagnostics."),
    ("What does the audio element do?", "It plays a direct audio stream supplied by a connected provider."),
    ("What is Media Session?", "A browser API for sharing media metadata and supported playback actions with the operating system or browser UI."),
    ("Does a PWA guarantee background playback?", "No. Browser and OS lifecycle policies and provider restrictions still apply."),
    ("What is a service worker?", "A background browser script that can cache app files and handle network requests. It does not keep music playback alive."),
    ("Why should API keys not be in config.js?", "Client-side code is public. Private credentials belong in server environment variables."),
    ("What does the manifest do?", "It tells the browser the install name, icons, theme colours, start URL and display mode."),
    ("How do you run the project locally?", "Use python -m http.server 8080 and open http://localhost:8080. Internet access is needed for CDN assets and provider APIs."),
]
table([["Question", "Student answer"]]+[[safe(q), safe(a)] for q,a in viva], [58 * mm, 114 * mm])

heading("10. Verification checklist")
verification = [
    ["Check", "Static build check"],
    ["Local HTML asset references", "Checked by tools/validate_project.py."],
    ["Duplicate HTML IDs", "Checked by tools/validate_project.py."],
    ["Original feature hooks", "Required player, queue, provider, navigation and diagnostic IDs checked."],
    ["Bootstrap version and CDN", "5.3.9 CSS/JS URLs, integrity values and framework classes checked."],
    ["JavaScript syntax", "Checked in the packaging workflow with node --check."],
    ["CSS brace balance", "Checked by tools/validate_project.py."],
    ["Responsive visual review", "Must still be manually reviewed on desktop, tablet and phone after downloading."],
    ["Real provider playback", "Requires network and working provider APIs; results vary by provider and track."],
    ["Physical Android background test", "Not performed by this source package build."],
]
table(verification, [59 * mm, 113 * mm])
story.append(P("Do not tell your teacher that every live provider, real Android device and 15-minute background scenario was tested unless you personally perform and record those tests. Static validation checks source consistency; it is not a substitute for a real browser/device test.", "CalloutTW"))

heading("Useful presentation sequence", 2)
for x in [
    "Open the Home view and explain the Bootstrap row/column structure.",
    "Resize the browser or use device emulation to show how columns stack on mobile.",
    "Explain the search input and quick-search buttons.",
    "Open the provider panel and explain that online status means the endpoint responded, not that every song is available.",
    "Play an eligible direct catalogue result and point out the now-playing card, queue and bottom player.",
    "Explain the difference between the direct HTML audio element and the official YouTube iframe.",
    "Open student-customization.js and explain one value you personally changed.",
    "Show the README and verification checklist.",
]:
    bullet(x)

# Final source list
story.append(Spacer(1, 6 * mm))
heading("11. Source files used for this explanation")
for path in [
    "index.html", "style.css", "student-customization.js", "app.js", "config.js",
    "service-worker.js", "manifest.webmanifest", "server.js", "package.json",
    "jamendo-bridge/server.js", "jamendo-bridge/package.json", "render.yaml",
    "README.md", "STUDENT-CUSTOMIZATION-GUIDE.md", "tools/validate_project.py"
]:
    pth = ROOT / path
    if pth.exists():
        story.append(P(f"<b>{safe(path)}</b> - {pth.stat().st_size:,} bytes - {len(pth.read_text(encoding='utf-8').splitlines())} text lines" if pth.suffix in {".html",".css",".js",".json",".md",".yaml",".py"} else f"<b>{safe(path)}</b>", "SmallTW"))
story.append(Spacer(1, 6))
story.append(P("End of guide. When you make your own changes, regenerate this PDF so its file descriptions and line references match your final source. The packaged project should always be treated as the source of truth.", "BodyTW"))

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    rightMargin=18 * mm, leftMargin=18 * mm,
    topMargin=20 * mm, bottomMargin=20 * mm,
    title="TuneWave Bootstrap Source Code Explanation",
    author="TuneWave project documentation"
)
doc.build(story, onFirstPage=add_page, onLaterPages=add_page)
print(f"Created {OUT} ({OUT.stat().st_size} bytes)")
