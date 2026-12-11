"""Build the NEO BRUTAL qBittorrent theme (.qbtheme) from source.

Outputs ./src (stylesheet.qss, config.json, assets/, icons/) and ./dist/neo-brutal.qbtheme
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
LUCIDE = ROOT / "node_modules/lucide-static/icons"


def find_qt_rcc():
    import PySide6

    package = Path(PySide6.__file__).parent
    for compiler in (package / "rcc.exe", package / "Qt/libexec/rcc"):
        if compiler.is_file():
            return compiler
    compiler = shutil.which("rcc") or shutil.which("pyside6-rcc")
    if compiler is None:
        raise FileNotFoundError("Qt's rcc was not found. Install PySide6-Essentials.")
    return compiler

# ---------- palette ----------
C = dict(
    ink="#000000",
    paper="#FFF4E0",   # window cream
    base="#FFFFFF",
    alt="#FFF9EC",
    yellow="#FFD23F",
    pink="#FF6FB5",
    cyan="#4DE1F0",
    green="#3DDC84",
    blue="#5B8CFF",
    red="#FF5A5A",
    orange="#FF9F43",
    purple="#B28DFF",
    grey="#D9D9D9",
    muted="#6B6B6B",
)
B = 3      # base border
S = 6      # border width incl. hard shadow
FONT = '"Bahnschrift", "Segoe UI", "Inter", "Helvetica Neue", Arial, sans-serif'
HEAD = '"Bahnschrift SemiBold", "Bahnschrift", "Segoe UI Black", "Arial Black", "Inter", sans-serif'
MONO = '"Cascadia Mono", "Consolas", "JetBrains Mono", "DejaVu Sans Mono", monospace'

# ---------- icons ----------
def lucide_inner(name):
    t = (LUCIDE / f"{name}.svg").read_text()
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    return re.search(r"<svg[^>]*>(.*)</svg>", t, re.S).group(1).strip()

def glyph(name, stroke=2.6, color="#000000"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="{stroke}" stroke-linecap="square" stroke-linejoin="miter">'
            f'{lucide_inner(name)}</svg>')

def chip(name, fill):
    # filled tile with hard shadow, glyph inside
    inner = lucide_inner(name)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
            '<rect x="3.2" y="3.2" width="20" height="20" fill="#000"/>'
            f'<rect x="1" y="1" width="20" height="20" fill="{fill}" stroke="#000" stroke-width="2"/>'
            '<g transform="translate(4.4 4.4) scale(0.55)" fill="none" stroke="#000" stroke-width="4.2" '
            f'stroke-linecap="square" stroke-linejoin="miter">{inner}</g></svg>')

GLYPHS = {
    "application-exit": "log-out", "application-rss": "rss", "application-url": "link",
    "browser-cookies": "cookie", "chart-line": "chart-line", "configure": "settings",
    "dialog-warning": "triangle-alert", "directory": "folder", "download": "arrow-down-to-line",
    "edit-clear": "x", "edit-copy": "copy", "edit-find": "search", "edit-rename": "pencil",
    "fileicon": "file", "filter-active": "activity", "filter-all": "list",
    "filter-inactive": "circle-dashed", "filter-stalled": "hourglass", "folder-documents": "folder-open",
    "folder-new": "folder-plus", "folder-remote": "folder-input", "force-recheck": "scan-search",
    "go-bottom": "chevrons-down", "go-down": "chevron-down", "go-top": "chevrons-up", "go-up": "chevron-up",
    "hash": "hash", "help-about": "info", "help-contents": "circle-question-mark", "insert-link": "link-2",
    "ip-blocked": "shield-ban", "list-add": "plus", "list-remove": "minus", "loading": "loader",
    "mail-inbox": "inbox", "name": "type", "network-connect": "network", "network-server": "server",
    "object-locked": "lock", "pause-session": "circle-pause", "peers": "users", "peers-add": "user-plus",
    "peers-remove": "user-minus", "plugins": "puzzle", "preferences-advanced": "sliders-horizontal",
    "preferences-bittorrent": "share-2", "preferences-desktop": "monitor", "preferences-webui": "globe",
    "ratio": "scale", "reannounce": "megaphone", "rss_read_article": "mail-open",
    "security-high": "shield-check", "security-low": "shield-alert", "set-location": "map-pin",
    "slow_off": "snail", "speedometer": "gauge", "system-log-out": "log-out", "tags": "tags",
    "task-reject": "circle-x", "torrent-creator": "file-plus", "torrent-magnet": "magnet",
    "torrent-start": "play", "torrent-start-forced": "fast-forward", "torrent-stop": "square",
    "trackerless": "wifi-off", "trackers": "radio-tower", "upload": "arrow-up-from-line",
    "view-categories": "layers", "view-preview": "eye", "view-refresh": "refresh-cw",
    "view-statistics": "chart-column", "wallet-open": "wallet",
}
CHIPS = {
    "downloading": ("arrow-down", C["green"]), "uploading": ("arrow-up", C["blue"]),
    "stalledDL": ("arrow-down", "#BFF5D6"), "stalledUP": ("arrow-up", "#CFDCFF"),
    "paused": ("pause", C["orange"]), "stopped": ("square", C["grey"]),
    "queued": ("clock", C["purple"]), "checked-completed": ("check", C["green"]),
    "task-complete": ("check", C["green"]), "error": ("x", C["red"]),
    "connected": ("globe", C["green"]), "disconnected": ("unplug", C["red"]),
    "firewalled": ("brick-wall", C["yellow"]), "slow": ("snail", C["yellow"]),
    "tracker-error": ("x", C["red"]), "tracker-warning": ("triangle-alert", C["yellow"]),
    "rss_unread_article": ("mail", C["pink"]),
}

# ---------- stylesheet ----------
QSS = f"""
/* ==========================================================
   NEO BRUTAL  //  qBittorrent theme
   thick ink borders, hard offset shadows, loud flat colour
   ========================================================== */

* {{
    font-family: {FONT};
    font-size: 10pt;
    color: {C['ink']};
    outline: 0;
}}
QWidget {{ background: {C['paper']}; selection-background-color: {C['yellow']}; selection-color: {C['ink']}; }}
QMainWindow::separator {{ background: {C['ink']}; width: {B}px; height: {B}px; }}
QDialog {{ background: {C['paper']}; }}
QLabel {{ background: transparent; }}

/* ---------- menu bar + menus ---------- */
QMenuBar {{
    background: {C['base']};
    border-bottom: {B}px solid {C['ink']};
    padding: 2px 4px;
    font-family: {HEAD};
    font-weight: 700;
}}
QMenuBar::item {{ background: transparent; padding: 5px 12px; border: 2px solid transparent; }}
QMenuBar::item:selected {{ background: {C['ink']}; color: {C['yellow']}; }}
QMenuBar::item:pressed {{ background: {C['yellow']}; color: {C['ink']}; border: 2px solid {C['ink']}; }}

QMenu {{
    background: {C['base']};
    border: {B}px solid {C['ink']};
    border-right-width: {S}px;
    border-bottom-width: {S}px;
    padding: 6px;
}}
QMenu::item {{ padding: 6px 28px 6px 30px; border: 2px solid transparent; font-weight: 600; }}
QMenu::item:selected {{ background: {C['yellow']}; border: 2px solid {C['ink']}; }}
QMenu::item:disabled {{ color: #9A9A9A; }}
QMenu::separator {{ height: {B}px; background: {C['ink']}; margin: 5px 2px; }}
QMenu::icon {{ padding-left: 8px; }}
QMenu::indicator {{ width: 14px; height: 14px; left: 8px; border: 2px solid {C['ink']}; background: {C['base']}; }}
QMenu::indicator:checked {{ background: {C['pink']}; image: url(:/uitheme/assets/check.svg); }}
QMenu::right-arrow {{ image: url(:/uitheme/assets/chevron-right.svg); width: 12px; height: 12px; right: 6px; }}

/* ---------- toolbar ---------- */
QToolBar {{
    background: {C['yellow']};
    border: none;
    border-bottom: {B}px solid {C['ink']};
    padding: 8px 8px 9px 8px;
    spacing: 8px;
}}
QToolBar::separator {{ background: {C['ink']}; width: {B}px; margin: 2px 6px; }}
QToolBar::handle {{ width: 0; }}
QToolButton {{
    background: {C['base']};
    border: {B}px solid {C['ink']};
    border-right-width: {S}px;
    border-bottom-width: {S}px;
    border-radius: 4px;
    padding: 4px 7px;
    font-family: {HEAD};
    font-weight: 700;
}}
QToolButton:hover {{ background: {C['pink']}; }}
QToolButton:pressed, QToolButton:checked {{
    background: {C['cyan']};
    border-top-width: {S}px; border-left-width: {S}px;
    border-right-width: {B}px; border-bottom-width: {B}px;
}}
QToolButton:disabled {{ background: {C['paper']}; border-color: #9A9A9A; color: #9A9A9A; }}
QToolButton::menu-indicator {{ image: url(:/uitheme/assets/chevron-down.svg); width: 10px; height: 10px; subcontrol-position: bottom right; }}
QToolButton#qt_toolbar_ext_button {{ background: {C['ink']}; border-color: {C['ink']}; min-width: 14px; }}

/* ---------- buttons ---------- */
QPushButton {{
    background: {C['base']};
    border: {B}px solid {C['ink']};
    border-right-width: {S}px;
    border-bottom-width: {S}px;
    border-radius: 4px;
    padding: 5px 16px;
    min-height: 18px;
    font-family: {HEAD};
    font-weight: 700;
}}
QPushButton:hover {{ background: {C['yellow']}; }}
QPushButton:default {{ background: {C['pink']}; }}
QPushButton:pressed, QPushButton:checked {{
    background: {C['cyan']};
    border-top-width: {S}px; border-left-width: {S}px;
    border-right-width: {B}px; border-bottom-width: {B}px;
}}
QPushButton:disabled {{ background: {C['paper']}; color: #9A9A9A; border-color: #9A9A9A; }}
QPushButton:flat {{ background: transparent; border: {B}px solid transparent; }}
QPushButton:flat:hover {{ background: {C['yellow']}; border: {B}px solid {C['ink']}; }}
QDialogButtonBox QPushButton {{ min-width: 72px; }}

/* ---------- inputs ---------- */
QLineEdit, QTextEdit, QPlainTextEdit, QAbstractSpinBox, QComboBox, QDateTimeEdit {{
    background: {C['base']};
    border: {B}px solid {C['ink']};
    border-right-width: 5px;
    border-bottom-width: 5px;
    border-radius: 4px;
    padding: 4px 8px;
    selection-background-color: {C['pink']};
    selection-color: {C['ink']};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QAbstractSpinBox:focus, QComboBox:focus {{
    background: #FFFDF2;
    border-color: {C['ink']};
    border-right-width: 7px;
    border-bottom-width: 7px;
}}
QLineEdit:disabled, QAbstractSpinBox:disabled, QComboBox:disabled {{ background: {C['paper']}; color: #9A9A9A; border-color: #9A9A9A; }}
QToolBar QLineEdit {{ min-width: 220px; padding: 5px 10px; font-weight: 600; }}
QTextEdit, QPlainTextEdit, QTextBrowser {{ font-family: {MONO}; font-size: 9pt; border-right-width: {B}px; border-bottom-width: {B}px; }}

QComboBox {{ padding-right: 34px; font-weight: 600; }}
QComboBox::drop-down {{
    subcontrol-origin: padding; subcontrol-position: top right;
    width: 26px; background: {C['yellow']};
    border-left: {B}px solid {C['ink']};
}}
QComboBox::down-arrow {{ image: url(:/uitheme/assets/chevron-down.svg); width: 12px; height: 12px; }}
QComboBox::down-arrow:on {{ image: url(:/uitheme/assets/chevron-up.svg); }}
QComboBox QAbstractItemView {{
    background: {C['base']};
    border: {B}px solid {C['ink']};
    selection-background-color: {C['yellow']};
    selection-color: {C['ink']};
    padding: 4px;
    outline: 0;
}}

QAbstractSpinBox {{ padding-right: 26px; font-weight: 600; }}
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {{
    subcontrol-origin: padding; width: 22px;
    background: {C['yellow']}; border-left: {B}px solid {C['ink']};
}}
QAbstractSpinBox::up-button {{ subcontrol-position: top right; border-bottom: 1px solid {C['ink']}; }}
QAbstractSpinBox::down-button {{ subcontrol-position: bottom right; border-top: 1px solid {C['ink']}; }}
QAbstractSpinBox::up-button:hover, QAbstractSpinBox::down-button:hover {{ background: {C['pink']}; }}
QAbstractSpinBox::up-arrow {{ image: url(:/uitheme/assets/chevron-up.svg); width: 9px; height: 9px; }}
QAbstractSpinBox::down-arrow {{ image: url(:/uitheme/assets/chevron-down.svg); width: 9px; height: 9px; }}

/* ---------- check / radio ---------- */
QCheckBox, QRadioButton {{ background: transparent; spacing: 8px; font-weight: 600; }}
QCheckBox::indicator, QGroupBox::indicator, QTreeView::indicator, QListView::indicator, QTableView::indicator {{
    width: 14px; height: 14px;
    background: {C['base']};
    border: 2px solid {C['ink']};
    border-right-width: 4px; border-bottom-width: 4px;
}}
QCheckBox::indicator:hover, QGroupBox::indicator:hover {{ background: {C['yellow']}; }}
QCheckBox::indicator:checked, QGroupBox::indicator:checked, QTreeView::indicator:checked, QListView::indicator:checked, QTableView::indicator:checked {{
    background: {C['pink']}; image: url(:/uitheme/assets/check.svg);
}}
QCheckBox::indicator:indeterminate, QTreeView::indicator:indeterminate {{ background: {C['yellow']}; image: url(:/uitheme/assets/minus.svg); }}
QCheckBox::indicator:disabled {{ background: {C['paper']}; border-color: #9A9A9A; }}
QRadioButton::indicator {{
    width: 14px; height: 14px; border-radius: 9px;
    border: 2px solid {C['ink']}; background: {C['base']};
}}
QRadioButton::indicator:hover {{ background: {C['yellow']}; }}
QRadioButton::indicator:checked {{
    background: qradialgradient(cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5,
        stop:0 {C['ink']}, stop:0.42 {C['ink']}, stop:0.5 {C['pink']}, stop:1 {C['pink']});
}}

/* ---------- group boxes (options dialog) ---------- */
QGroupBox {{
    background: {C['base']};
    border: {B}px solid {C['ink']};
    border-right-width: {S}px; border-bottom-width: {S}px;
    margin-top: 16px;
    padding: 18px 10px 10px 10px;
    font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin; subcontrol-position: top left;
    left: 12px; padding: 3px 10px;
    background: {C['ink']}; color: {C['yellow']};
    font-family: {HEAD}; font-weight: 800;
}}
QGroupBox QWidget {{ background: transparent; }}
QGroupBox QLineEdit, QGroupBox QAbstractSpinBox, QGroupBox QComboBox {{ background: {C['base']}; }}
QGroupBox QPushButton {{ background: {C['base']}; }}
QGroupBox QPushButton:hover {{ background: {C['yellow']}; }}

/* ---------- item views ---------- */
QAbstractItemView {{
    background: {C['base']};
    alternate-background-color: {C['alt']};
    border: {B}px solid {C['ink']};
    selection-background-color: {C['yellow']};
    selection-color: {C['ink']};
    gridline-color: {C['ink']};
    outline: 0;
}}
QTreeView::item, QListView::item, QTableView::item {{ padding: 3px 4px; border: none; }}
QTreeView::item:hover, QListView::item:hover {{ background: #FFE9A8; }}
QTreeView::item:selected, QListView::item:selected, QTableView::item:selected {{ background: {C['yellow']}; color: {C['ink']}; }}
QTreeView::item:selected:!active, QListView::item:selected:!active {{ background: #FFE58A; }}

QTreeView::branch {{ background: transparent; }}
QTreeView::branch:has-children:!has-siblings:closed,
QTreeView::branch:closed:has-children:has-siblings {{ image: url(:/uitheme/assets/chevron-right.svg); }}
QTreeView::branch:open:has-children:!has-siblings,
QTreeView::branch:open:has-children:has-siblings {{ image: url(:/uitheme/assets/chevron-down.svg); }}

/* sidebar filter lists (status / categories / tags / trackers) */
QListWidget, QListView {{ font-weight: 600; }}
QListView::item:selected, QListWidget::item:selected,
QListView::item:selected:!active, QListWidget::item:selected:!active {{ background: {C['pink']}; color: {C['ink']}; }}

QHeaderView {{ background: {C['cyan']}; border: none; }}
QHeaderView::section {{
    background: {C['cyan']};
    color: {C['ink']};
    padding: 6px 8px;
    border: none;
    border-right: 2px solid {C['ink']};
    border-bottom: {B}px solid {C['ink']};
    font-family: {HEAD};
    font-weight: 800;
}}
QHeaderView::section:hover {{ background: {C['yellow']}; }}
QHeaderView::section:pressed {{ background: {C['pink']}; }}
QHeaderView::down-arrow {{ image: url(:/uitheme/assets/chevron-down.svg); width: 10px; height: 10px; subcontrol-position: center right; right: 6px; }}
QHeaderView::up-arrow {{ image: url(:/uitheme/assets/chevron-up.svg); width: 10px; height: 10px; subcontrol-position: center right; right: 6px; }}
QTableCornerButton::section {{ background: {C['ink']}; border: none; }}

/* ---------- progress ---------- */
QProgressBar {{
    background: {C['base']};
    border: 2px solid {C['ink']};
    border-radius: 0;
    text-align: center;
    font-family: {HEAD};
    font-weight: 800;
    color: {C['ink']};
}}
QProgressBar::chunk {{ background: {C['green']}; border-right: 2px solid {C['ink']}; }}

/* ---------- tabs ---------- */
QTabWidget::pane {{ border: {B}px solid {C['ink']}; background: {C['paper']}; top: -{B}px; }}
QTabBar {{ background: transparent; }}
QTabBar::tab {{
    background: {C['base']};
    border: {B}px solid {C['ink']};
    padding: 6px 16px;
    margin-right: 6px;
    font-family: {HEAD};
    font-weight: 800;
}}
QTabBar::tab:top {{ border-bottom: none; margin-top: 6px; }}
QTabBar::tab:hover {{ background: {C['pink']}; }}
QTabBar::tab:selected {{ background: {C['yellow']}; margin-top: 0; padding-bottom: 9px; }}
QTabBar::close-button {{ image: url(:/uitheme/assets/x.svg); subcontrol-position: right; }}
QTabBar::close-button:hover {{ background: {C['red']}; }}
QTabBar QToolButton {{ background: {C['yellow']}; border-width: 2px; padding: 0; }}

/* ---------- scrollbars ---------- */
QScrollBar:vertical {{ background: {C['paper']}; width: 16px; margin: 0; border-left: 2px solid {C['ink']}; }}
QScrollBar:horizontal {{ background: {C['paper']}; height: 16px; margin: 0; border-top: 2px solid {C['ink']}; }}
QScrollBar::handle {{ background: {C['pink']}; border: 2px solid {C['ink']}; }}
QScrollBar::handle:hover {{ background: {C['yellow']}; }}
QScrollBar::handle:pressed {{ background: {C['cyan']}; }}
QScrollBar::handle:vertical {{ min-height: 36px; margin: 2px; }}
QScrollBar::handle:horizontal {{ min-width: 36px; margin: 2px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; border: none; background: none; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
QAbstractScrollArea::corner {{ background: {C['ink']}; }}

/* ---------- sliders ---------- */
QSlider::groove:horizontal {{ height: 6px; background: {C['ink']}; }}
QSlider::handle:horizontal {{ width: 14px; margin: -8px 0; background: {C['yellow']}; border: {B}px solid {C['ink']}; }}
QSlider::groove:vertical {{ width: 6px; background: {C['ink']}; }}
QSlider::handle:vertical {{ height: 14px; margin: 0 -8px; background: {C['yellow']}; border: {B}px solid {C['ink']}; }}

/* ---------- splitters ---------- */
QSplitter::handle {{ background: {C['ink']}; }}
QSplitter::handle:horizontal {{ width: {B}px; }}
QSplitter::handle:vertical {{ height: {B}px; }}
QSplitter::handle:hover {{ background: {C['pink']}; }}

/* ---------- status bar ---------- */
QStatusBar {{
    background: {C['ink']};
    color: {C['paper']};
    border-top: {B}px solid {C['ink']};
    font-family: {HEAD};
    font-weight: 700;
}}
QStatusBar QWidget, QStatusBar QLabel {{ background: transparent; color: {C['paper']}; }}
QStatusBar::item {{ border: none; }}
QStatusBar QFrame {{ color: {C['yellow']}; }}
QStatusBar QPushButton, QStatusBar QToolButton {{
    background: transparent; color: {C['yellow']};
    border: 2px solid transparent; padding: 2px 8px; min-height: 0;
}}
QStatusBar QPushButton:hover, QStatusBar QToolButton:hover {{ background: {C['yellow']}; color: {C['ink']}; border: 2px solid {C['yellow']}; }}

/* ---------- tooltips / misc ---------- */
QToolTip {{
    background: {C['ink']}; color: {C['yellow']};
    border: 2px solid {C['yellow']};
    padding: 5px 8px; font-weight: 700;
}}
QFrame[frameShape="4"], QFrame[frameShape="5"] {{ color: {C['ink']}; background: {C['ink']}; max-height: {B}px; }}
QScrollArea {{ border: none; }}
QDockWidget::title {{ background: {C['ink']}; color: {C['yellow']}; padding: 6px; font-weight: 800; }}
QSizeGrip {{ background: transparent; }}
"""

CONFIG = {
    "colors": {
        # palette
        "Palette.Window": C["paper"], "Palette.WindowText": C["ink"],
        "Palette.Base": C["base"], "Palette.AlternateBase": C["alt"],
        "Palette.Text": C["ink"], "Palette.ToolTipBase": C["ink"], "Palette.ToolTipText": C["yellow"],
        "Palette.BrightText": C["base"], "Palette.Highlight": C["yellow"], "Palette.HighlightedText": C["ink"],
        "Palette.Button": C["base"], "Palette.ButtonText": C["ink"],
        "Palette.Link": "#1C4FD8", "Palette.LinkVisited": "#7A3FD1",
        "Palette.Light": C["base"], "Palette.Midlight": C["paper"], "Palette.Mid": "#9A9A9A",
        "Palette.Dark": C["ink"], "Palette.Shadow": C["ink"],
        "Palette.WindowTextDisabled": "#9A9A9A", "Palette.TextDisabled": "#9A9A9A",
        "Palette.ToolTipTextDisabled": "#9A9A9A", "Palette.BrightTextDisabled": "#9A9A9A",
        "Palette.HighlightedTextDisabled": "#5A5A5A", "Palette.ButtonTextDisabled": "#9A9A9A",
        # log
        "Log.TimeStamp": C["muted"], "Log.Normal": C["ink"], "Log.Info": "#1C4FD8",
        "Log.Warning": "#A15C00", "Log.Critical": "#D41E1E", "Log.BannedPeer": "#D41E1E",
        # rss
        "RSS.ReadArticle": C["muted"], "RSS.UnreadArticle": "#1C4FD8",
        # transfer list (row text, needs contrast on white)
        "TransferList.Downloading": "#0B7A3E", "TransferList.StalledDownloading": "#3E6B52",
        "TransferList.DownloadingMetadata": "#0B7A3E", "TransferList.ForcedDownloadingMetadata": "#0B7A3E",
        "TransferList.ForcedDownloading": "#0B7A3E",
        "TransferList.Uploading": "#1C4FD8", "TransferList.StalledUploading": "#4A5C8C",
        "TransferList.ForcedUploading": "#1C4FD8",
        "TransferList.QueuedDownloading": "#6A35C2", "TransferList.QueuedUploading": "#6A35C2",
        "TransferList.CheckingDownloading": "#0E7490", "TransferList.CheckingUploading": "#0E7490",
        "TransferList.CheckingResumeData": "#0E7490",
        "TransferList.StoppedDownloading": C["muted"], "TransferList.StoppedUploading": C["muted"],
        "TransferList.Moving": "#0E7490", "TransferList.MissingFiles": "#D41E1E", "TransferList.Error": "#D41E1E",
        # pieces + progress
        "PiecesBar.Border": C["ink"], "PiecesBar.Piece": C["blue"],
        "PiecesBar.PartialPiece": C["yellow"], "PiecesBar.MissingPiece": C["base"],
        "ProgressBar": C["green"],
    }
}

def main():
    if SRC.exists():
        shutil.rmtree(SRC)
    (SRC / "icons").mkdir(parents=True)
    (SRC / "assets").mkdir()
    (SRC / "stylesheet.qss").write_text(QSS.strip() + "\n")
    (SRC / "config.json").write_text(json.dumps(CONFIG, indent=2) + "\n")
    for a, n, s in [("check", "check", 4), ("minus", "minus", 4), ("x", "x", 3.4),
                    ("chevron-down", "chevron-down", 3.6), ("chevron-up", "chevron-up", 3.6),
                    ("chevron-right", "chevron-right", 3.6)]:
        (SRC / "assets" / f"{a}.svg").write_text(glyph(n, s))
    for k, v in GLYPHS.items():
        (SRC / "icons" / f"{k}.svg").write_text(glyph(v))
    for k, (n, fill) in CHIPS.items():
        (SRC / "icons" / f"{k}.svg").write_text(chip(n, fill))
    files = sorted(p.relative_to(SRC).as_posix() for p in SRC.rglob("*") if p.is_file())
    qrc = '<!DOCTYPE RCC>\n<RCC version="1.0">\n  <qresource prefix="/">\n' + \
          "".join(f"    <file>{f}</file>\n" for f in files) + "  </qresource>\n</RCC>\n"
    (SRC / "resources.qrc").write_text(qrc)
    (ROOT / "dist").mkdir(exist_ok=True)
    out = ROOT / "dist/neo-brutal.qbtheme"
    subprocess.run([str(find_qt_rcc()), "--binary", "--compress-algo", "zlib", "resources.qrc", "-o", str(out)], cwd=SRC, check=True)
    print(f"{len(files)} files -> {out} ({out.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
