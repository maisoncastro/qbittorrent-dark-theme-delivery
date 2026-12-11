"""Build DELIVERY DARK: a dark Neo-Swiss qBittorrent theme in The Delivery Agency's visual language.

Outputs ./src-swiss and ./dist/delivery-dark.qbtheme
"""
import argparse, json, shutil, subprocess
from pathlib import Path
import build as base  # reuse lucide helpers + icon map

ROOT = Path(__file__).parent
SRC = ROOT / "src-swiss"

# ---------- tokens (from thedelivery.agency) ----------
C = dict(
    bg="#1C1C1B",        # window
    panel="#232323",     # site's dark theme-color; menus, raised surfaces
    chip="#2E2E2C",      # dark twin of the site's #EBECE7 nav chips
    rule="#3A3A38",      # hairlines
    rule2="#4A4A47",
    text="#F7F7F5",      # site background, used as ink here
    muted="#8C8C88",
    faint="#5E5E5A",
    accent="#D6FA52",    # chartreuse CTA
    accent_ink="#232323",
    red="#E5534B",       # site #D83A3A, lifted for dark backgrounds
    sel="#33381F",       # chartreuse at ~14% over bg
    alt="#202020",
)
SANS = '"Hanken Grotesk", "Helvetica Neue", "Neue Haas Grotesk Text Pro", "Inter", "Segoe UI", Arial, sans-serif'
MONO = '"Fragment Mono", "JetBrains Mono", "Cascadia Mono", "Consolas", monospace'

def glyph(name, color, stroke=1.75):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="square" stroke-linejoin="miter">'
            f'{base.lucide_inner(name)}</svg>')

def tile(name, fill=None, outline=None, ink=C["accent_ink"]):
    """Flat square status tile. Filled = active state, outlined = idle state. No shadows, no radius."""
    inner = base.lucide_inner(name)
    if fill:
        box = f'<rect x="2" y="2" width="20" height="20" fill="{fill}"/>'
    else:
        box = f'<rect x="2.75" y="2.75" width="18.5" height="18.5" fill="none" stroke="{outline}" stroke-width="1.5"/>'
        ink = outline
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">' + box +
            f'<g transform="translate(5.5 5.5) scale(0.5417)" fill="none" stroke="{ink}" stroke-width="3" '
            f'stroke-linecap="square" stroke-linejoin="miter">{inner}</g></svg>')

GLYPHS = dict(base.GLYPHS)
GLYPHS["filter-all"] = "asterisk"   # the Delivery* asterisk
TILES = {
    "downloading": ("arrow-down", dict(fill=C["accent"])),
    "uploading": ("arrow-up", dict(fill=C["text"])),
    "stalledDL": ("arrow-down", dict(outline=C["muted"])),
    "stalledUP": ("arrow-up", dict(outline=C["muted"])),
    "paused": ("pause", dict(outline=C["muted"])),
    "stopped": ("square", dict(outline=C["faint"])),
    "queued": ("clock", dict(outline=C["text"])),
    "checked-completed": ("check", dict(fill=C["text"])),
    "task-complete": ("check", dict(fill=C["accent"])),
    "error": ("x", dict(fill=C["red"])),
    "connected": ("check", dict(fill=C["accent"])),
    "disconnected": ("x", dict(fill=C["red"])),
    "firewalled": ("brick-wall", dict(outline=C["accent"])),
    "slow": ("snail", dict(fill=C["accent"])),
    "tracker-error": ("x", dict(fill=C["red"])),
    "tracker-warning": ("triangle-alert", dict(outline=C["accent"])),
    "rss_unread_article": ("mail", dict(fill=C["accent"])),
}

QSS = f"""
/* ==========================================================
   DELIVERY DARK  //  qBittorrent theme
   neo-swiss: hairline grid, zero radius, one accent
   The Delivery Agency, Montreal
   ========================================================== */

* {{ font-family: {SANS}; font-size: 10pt; color: {C['text']}; outline: 0; }}
QWidget {{ background: {C['bg']}; selection-background-color: {C['accent']}; selection-color: {C['accent_ink']}; }}
QMainWindow::separator {{ background: {C['rule']}; width: 1px; height: 1px; }}
QLabel, QCheckBox, QRadioButton {{ background: transparent; }}

/* ---------- menu bar + menus ---------- */
QMenuBar {{ background: {C['bg']}; border-bottom: 1px solid {C['rule']}; padding: 4px 8px; }}
QMenuBar::item {{ background: transparent; padding: 6px 12px; }}
QMenuBar::item:selected {{ background: {C['chip']}; }}
QMenuBar::item:pressed {{ background: {C['accent']}; color: {C['accent_ink']}; }}
QMenu {{ background: {C['panel']}; border: 1px solid {C['rule2']}; padding: 6px 0; }}
QMenu::item {{ padding: 7px 32px 7px 34px; background: transparent; }}
QMenu::item:selected {{ background: {C['chip']}; }}
QMenu::item:disabled {{ color: {C['faint']}; }}
QMenu::separator {{ height: 1px; background: {C['rule']}; margin: 6px 0; }}
QMenu::icon {{ padding-left: 10px; }}
QMenu::indicator {{ width: 12px; height: 12px; left: 10px; border: 1px solid {C['muted']}; background: transparent; }}
QMenu::indicator:checked {{ background: {C['accent']}; border-color: {C['accent']}; image: url(:/uitheme/assets/check-dark.svg); }}
QMenu::right-arrow {{ image: url(:/uitheme/assets/chevron-right.svg); width: 12px; height: 12px; right: 8px; }}

/* ---------- toolbar: nav chips ---------- */
QToolBar {{ background: {C['bg']}; border: none; border-bottom: 1px solid {C['rule']}; padding: 10px 12px; spacing: 4px; }}
QToolBar::separator {{ background: {C['rule']}; width: 1px; margin: 4px 10px; }}
QToolBar::handle {{ width: 0; }}
QToolButton {{ background: {C['chip']}; border: none; border-radius: 0; padding: 6px 9px; }}
QToolButton:hover {{ background: {C['rule2']}; }}
QToolButton:pressed {{ background: {C['rule']}; }}
QToolButton:checked {{ background: {C['chip']}; border-bottom: 2px solid {C['accent']}; }}
QToolButton:disabled {{ background: transparent; color: {C['faint']}; }}
QToolButton::menu-indicator {{ image: url(:/uitheme/assets/chevron-down.svg); width: 9px; height: 9px; subcontrol-position: bottom right; }}

/* ---------- buttons ---------- */
QPushButton {{ background: {C['chip']}; border: none; border-radius: 0; padding: 7px 16px; min-height: 16px; }}
QPushButton:hover {{ background: {C['rule2']}; }}
QPushButton:pressed {{ background: {C['rule']}; }}
QPushButton:checked {{ background: {C['chip']}; border-bottom: 2px solid {C['accent']}; padding-bottom: 5px; }}
QPushButton:default {{ background: {C['accent']}; color: {C['accent_ink']}; font-weight: 600; }}
QPushButton:default:hover {{ background: #E3FF7A; }}
QPushButton:disabled {{ background: {C['panel']}; color: {C['faint']}; }}
QPushButton:flat {{ background: transparent; }}
QPushButton:flat:hover {{ background: {C['chip']}; }}
QDialogButtonBox QPushButton {{ min-width: 84px; }}

/* ---------- inputs ---------- */
QLineEdit, QTextEdit, QPlainTextEdit, QAbstractSpinBox, QComboBox, QDateTimeEdit {{
    background: transparent; border: 1px solid {C['rule2']}; border-radius: 0; padding: 6px 9px;
    selection-background-color: {C['accent']}; selection-color: {C['accent_ink']};
}}
QLineEdit:hover, QAbstractSpinBox:hover, QComboBox:hover {{ border-color: {C['muted']}; }}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QAbstractSpinBox:focus, QComboBox:focus {{ border-color: {C['accent']}; }}
QLineEdit:disabled, QAbstractSpinBox:disabled, QComboBox:disabled {{ color: {C['faint']}; border-color: {C['rule']}; }}
QToolBar QLineEdit {{ min-width: 260px; background: {C['panel']}; border-color: {C['rule']}; font-family: {MONO}; font-size: 9pt; }}
QTextEdit, QPlainTextEdit, QTextBrowser {{ font-family: {MONO}; font-size: 9pt; background: {C['bg']}; border-color: {C['rule']}; }}

QComboBox {{ padding-right: 30px; }}
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: top right; width: 26px; border: none; background: transparent; }}
QComboBox::down-arrow {{ image: url(:/uitheme/assets/chevron-down.svg); width: 11px; height: 11px; }}
QComboBox::down-arrow:on {{ image: url(:/uitheme/assets/chevron-up.svg); }}
QComboBox QAbstractItemView {{ background: {C['panel']}; border: 1px solid {C['rule2']}; padding: 4px 0; outline: 0;
    selection-background-color: {C['chip']}; selection-color: {C['text']}; }}

QAbstractSpinBox {{ padding-right: 24px; font-family: {MONO}; font-size: 9pt; }}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{ subcontrol-origin: padding; width: 20px; background: transparent; border: none; border-left: 1px solid {C['rule']}; }}
QAbstractSpinBox::up-button {{ subcontrol-position: top right; }}
QAbstractSpinBox::down-button {{ subcontrol-position: bottom right; }}
QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover {{ background: {C['chip']}; }}
QAbstractSpinBox::up-arrow {{ image: url(:/uitheme/assets/chevron-up.svg); width: 9px; height: 9px; }}
QAbstractSpinBox::down-arrow {{ image: url(:/uitheme/assets/chevron-down.svg); width: 9px; height: 9px; }}

/* ---------- check / radio ---------- */
QCheckBox, QRadioButton {{ spacing: 10px; }}
QCheckBox::indicator, QGroupBox::indicator, QTreeView::indicator, QListView::indicator, QTableView::indicator {{
    width: 12px; height: 12px; background: transparent; border: 1px solid {C['muted']}; border-radius: 0;
}}
QCheckBox::indicator:hover, QGroupBox::indicator:hover {{ border-color: {C['text']}; }}
QCheckBox::indicator:checked, QGroupBox::indicator:checked, QTreeView::indicator:checked, QListView::indicator:checked, QTableView::indicator:checked {{
    background: {C['accent']}; border-color: {C['accent']}; image: url(:/uitheme/assets/check-dark.svg);
}}
QCheckBox::indicator:indeterminate, QTreeView::indicator:indeterminate {{ background: {C['muted']}; border-color: {C['muted']}; image: url(:/uitheme/assets/minus-dark.svg); }}
QCheckBox::indicator:disabled {{ border-color: {C['faint']}; }}
QRadioButton::indicator {{ width: 12px; height: 12px; border-radius: 7px; border: 1px solid {C['muted']}; background: transparent; }}
QRadioButton::indicator:hover {{ border-color: {C['text']}; }}
QRadioButton::indicator:checked {{ border-color: {C['accent']};
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5, stop:0 {C['accent']}, stop:0.5 {C['accent']}, stop:0.56 transparent, stop:1 transparent); }}

/* ---------- group boxes: ruled sections, like the site's numbered rows ---------- */
QGroupBox {{ font-family: {MONO}; font-size: 8.5pt; color: {C['muted']}; background: transparent; border: none; border-top: 1px solid {C['rule']}; margin-top: 26px; padding: 16px 2px 6px 2px; }}
QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; left: 0; padding: 0 10px 6px 0;
    color: {C['muted']}; font-family: {MONO}; font-size: 8.5pt; }}
QGroupBox QWidget {{ background: transparent; }}
QGroupBox QPushButton {{ background: {C['chip']}; }}
QGroupBox QPushButton:default {{ background: {C['accent']}; }}

/* ---------- item views ---------- */
QAbstractItemView {{ background: {C['bg']}; alternate-background-color: {C['alt']}; border: 1px solid {C['rule']};
    selection-background-color: {C['sel']}; selection-color: {C['text']}; gridline-color: {C['rule']}; outline: 0; }}
QTreeView::item, QListView::item, QTableView::item {{ padding: 4px 4px; border: none; }}
QListWidget::item, QListView::item {{ border-left: 2px solid transparent; }}
QTreeView::item:hover, QListView::item:hover {{ background: {C['panel']}; }}
QTreeView::item:selected, QListView::item:selected, QTableView::item:selected,
QTreeView::item:selected:!active, QListView::item:selected:!active {{ background: {C['sel']}; color: {C['text']}; }}
QTreeView::branch {{ background: transparent; }}
QTreeView::branch:has-children:!has-siblings:closed,
QTreeView::branch:closed:has-children:has-siblings {{ image: url(:/uitheme/assets/chevron-right.svg); }}
QTreeView::branch:open:has-children:!has-siblings,
QTreeView::branch:open:has-children:has-siblings {{ image: url(:/uitheme/assets/chevron-down.svg); }}

/* sidebar filters: borderless list, accent bar on the active filter */
QListWidget, QListView {{ border: none; background: transparent; }}
QListView::item:selected, QListWidget::item:selected,
QListView::item:selected:!active, QListWidget::item:selected:!active {{
    background: {C['chip']}; border-left: 2px solid {C['accent']}; color: {C['text']}; }}

QHeaderView {{ background: {C['bg']}; border: none; }}
QHeaderView::section {{ background: {C['bg']}; color: {C['muted']}; padding: 8px 8px 7px 8px; border: none;
    border-right: 1px solid {C['rule']}; border-bottom: 1px solid {C['rule2']}; font-family: {MONO}; font-size: 8.5pt; }}
QHeaderView::section:hover {{ color: {C['text']}; background: {C['panel']}; }}
QHeaderView::down-arrow {{ image: url(:/uitheme/assets/chevron-down-accent.svg); width: 9px; height: 9px; subcontrol-position: center right; right: 6px; }}
QHeaderView::up-arrow {{ image: url(:/uitheme/assets/chevron-up-accent.svg); width: 9px; height: 9px; subcontrol-position: center right; right: 6px; }}
QTableCornerButton::section {{ background: {C['bg']}; border: none; }}

/* ---------- progress ---------- */
QProgressBar {{ background: {C['chip']}; border: none; border-radius: 0; text-align: center; color: {C['text']};
    font-family: {MONO}; font-size: 8.5pt; }}
QProgressBar::chunk {{ background: #5E6E25; }}

/* ---------- tabs: text links with an accent underline ---------- */
QTabWidget::pane {{ border: none; border-top: 1px solid {C['rule']}; background: {C['bg']}; top: -1px; }}
QTabBar {{ background: transparent; }}
QTabBar::tab {{ background: transparent; color: {C['muted']}; border: none; border-bottom: 2px solid transparent;
    padding: 10px 14px 9px 14px; margin-right: 2px; }}
QTabBar::tab:hover {{ color: {C['text']}; }}
QTabBar::tab:selected {{ color: {C['text']}; border-bottom: 2px solid {C['accent']}; }}
QTabBar::close-button {{ image: url(:/uitheme/assets/x.svg); subcontrol-position: right; }}
QTabBar::close-button:hover {{ background: {C['red']}; }}
QTabBar QToolButton {{ background: {C['bg']}; padding: 0; }}

/* ---------- scrollbars: thin rails ---------- */
QScrollBar:vertical {{ background: transparent; width: 9px; margin: 0; border: none; }}
QScrollBar:horizontal {{ background: transparent; height: 9px; margin: 0; border: none; }}
QScrollBar::handle {{ background: {C['rule2']}; border: none; }}
QScrollBar::handle:hover {{ background: {C['muted']}; }}
QScrollBar::handle:pressed {{ background: {C['accent']}; }}
QScrollBar::handle:vertical {{ min-height: 40px; margin: 2px; }}
QScrollBar::handle:horizontal {{ min-width: 40px; margin: 2px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; border: none; background: none; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
QAbstractScrollArea::corner {{ background: {C['bg']}; }}

/* ---------- sliders ---------- */
QSlider::groove:horizontal {{ height: 1px; background: {C['rule2']}; }}
QSlider::sub-page:horizontal {{ height: 1px; background: {C['accent']}; }}
QSlider::handle:horizontal {{ width: 10px; height: 10px; margin: -5px 0; background: {C['accent']}; }}
QSlider::groove:vertical {{ width: 1px; background: {C['rule2']}; }}
QSlider::handle:vertical {{ width: 10px; height: 10px; margin: 0 -5px; background: {C['accent']}; }}

/* ---------- splitters ---------- */
QSplitter::handle {{ background: {C['rule']}; }}
QSplitter::handle:horizontal {{ width: 1px; }}
QSplitter::handle:vertical {{ height: 1px; }}
QSplitter::handle:hover {{ background: {C['accent']}; }}

/* ---------- status bar: mono readout ---------- */
QStatusBar {{ background: {C['bg']}; border-top: 1px solid {C['rule']}; font-family: {MONO}; font-size: 8.5pt; }}
QStatusBar QWidget, QStatusBar QLabel {{ background: transparent; color: #B8B8B2; font-family: {MONO}; font-size: 8.5pt; }}
QStatusBar::item {{ border: none; }}
QStatusBar QFrame[frameShape="5"] {{ color: {C['rule']}; }}
QStatusBar QPushButton, QStatusBar QToolButton {{ background: transparent; color: {C['text']}; border: none; padding: 3px 10px; min-height: 0; }}
QStatusBar QPushButton:hover, QStatusBar QToolButton:hover {{ background: {C['chip']}; }}

/* ---------- misc ---------- */
QToolTip {{ background: {C['accent']}; color: {C['accent_ink']}; border: none; padding: 6px 9px; font-family: {MONO}; font-size: 8.5pt; }}
QFrame[frameShape="4"], QFrame[frameShape="5"] {{ color: {C['rule']}; background: {C['rule']}; max-height: 1px; }}
QScrollArea {{ border: none; }}
QDockWidget::title {{ background: {C['bg']}; color: {C['muted']}; padding: 8px; font-family: {MONO}; }}
QDialog {{ background: {C['bg']}; }}
"""

TL = {
    "Downloading": C["accent"], "StalledDownloading": C["muted"], "DownloadingMetadata": C["accent"],
    "ForcedDownloadingMetadata": C["accent"], "ForcedDownloading": C["accent"],
    "Uploading": C["text"], "StalledUploading": C["muted"], "ForcedUploading": C["text"],
    "QueuedDownloading": "#B8B8B2", "QueuedUploading": "#B8B8B2",
    "CheckingDownloading": "#C9D9A0", "CheckingUploading": "#C9D9A0", "CheckingResumeData": "#C9D9A0",
    "StoppedDownloading": C["faint"], "StoppedUploading": C["faint"],
    "Moving": "#C9D9A0", "MissingFiles": C["red"], "Error": C["red"],
}
PAL = {
    "Window": C["bg"], "WindowText": C["text"], "Base": C["bg"], "AlternateBase": C["alt"], "Text": C["text"],
    "ToolTipBase": C["accent"], "ToolTipText": C["accent_ink"], "BrightText": C["accent"],
    "Highlight": C["accent"], "HighlightedText": C["accent_ink"], "Button": C["chip"], "ButtonText": C["text"],
    "Link": C["accent"], "LinkVisited": "#B5D44A", "Light": C["rule2"], "Midlight": C["rule"], "Mid": C["chip"],
    "Dark": "#141414", "Shadow": "#000000",
    "WindowTextDisabled": C["faint"], "TextDisabled": C["faint"], "ToolTipTextDisabled": C["faint"],
    "BrightTextDisabled": C["faint"], "HighlightedTextDisabled": C["faint"], "ButtonTextDisabled": C["faint"],
}
COLORS = {f"Palette.{k}": v for k, v in PAL.items()}
COLORS.update({
    "Log.TimeStamp": C["muted"], "Log.Normal": C["text"], "Log.Info": C["accent"], "Log.Warning": "#F2C14E",
    "Log.Critical": C["red"], "Log.BannedPeer": C["red"],
    "RSS.ReadArticle": C["muted"], "RSS.UnreadArticle": C["accent"],
    "PiecesBar.Border": C["rule2"], "PiecesBar.Piece": C["accent"], "PiecesBar.PartialPiece": "#7C8C3A",
    "PiecesBar.MissingPiece": C["chip"], "ProgressBar": "#5E6E25",
})
COLORS.update({f"TransferList.{k}": v for k, v in TL.items()})
# same values for both light and dark system modes: this theme is always dark
CONFIG = {"colors": COLORS, "colors.dark": COLORS}

def regenerate_sources():
    if not base.LUCIDE.is_dir():
        raise FileNotFoundError("Install lucide-static in node_modules before regenerating the theme.")
    if SRC.exists():
        shutil.rmtree(SRC)
    (SRC / "icons").mkdir(parents=True)
    (SRC / "assets").mkdir()
    (SRC / "stylesheet.qss").write_text(QSS.strip() + "\n")
    (SRC / "config.json").write_text(json.dumps(CONFIG, indent=2) + "\n")
    A = SRC / "assets"
    (A / "check-dark.svg").write_text(glyph("check", C["accent_ink"], 3.5))
    (A / "minus-dark.svg").write_text(glyph("minus", C["accent_ink"], 3.5))
    (A / "x.svg").write_text(glyph("x", C["text"], 2))
    for n in ["chevron-down", "chevron-up", "chevron-right"]:
        (A / f"{n}.svg").write_text(glyph(n, C["text"], 2))
        (A / f"{n}-accent.svg").write_text(glyph(n, C["accent"], 2.5))
    for k, v in GLYPHS.items():
        (SRC / "icons" / f"{k}.svg").write_text(glyph(v, C["text"]))
    for k, (n, kw) in TILES.items():
        (SRC / "icons" / f"{k}.svg").write_text(tile(n, **kw))
    files = sorted(p.relative_to(SRC).as_posix() for p in SRC.rglob("*") if p.is_file())
    (SRC / "resources.qrc").write_text('<!DOCTYPE RCC>\n<RCC version="1.0">\n  <qresource prefix="/">\n' +
        '    <file alias="THIRD-PARTY-LICENSES.txt">../THIRD-PARTY-LICENSES.txt</file>\n' +
        "".join(f"    <file>{f}</file>\n" for f in files) + "  </qresource>\n</RCC>\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle-only", action="store_true", help="Compile the existing src-swiss assets.")
    args = parser.parse_args()
    compiler = base.find_qt_rcc()
    if not args.bundle_only:
        regenerate_sources()
    out = ROOT / "dist/delivery-dark.qbtheme"
    out.parent.mkdir(exist_ok=True)
    subprocess.run([str(compiler), "--binary", "--compress-algo", "zlib", "resources.qrc", "-o", str(out)], cwd=SRC, check=True)
    print(f"{out.relative_to(ROOT)} ({out.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
