"""Render a mock qBittorrent window with the compiled .qbtheme, the same way qBittorrent loads it."""
import json, os, sys
if sys.platform != 'win32':
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import Qt, QResource, QFile, QRect, QSize, QTimer
from PySide6.QtGui import QIcon, QPalette, QColor, QPainter, QFont, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import *

THEME = sys.argv[1] if len(sys.argv) > 1 else "dist/delivery-dark.qbtheme"
OUT = sys.argv[2] if len(sys.argv) > 2 else "shots"
os.makedirs(OUT, exist_ok=True)

app = QApplication([])
app.setStyle("Fusion")
import glob
from PySide6.QtGui import QFontDatabase
for f in glob.glob("node_modules/@fontsource/*/files/*-latin-*-normal.woff"):
    QFontDatabase.addApplicationFont(f)  # qBittorrent on Windows uses the platform style; Fusion is closest offscreen
assert QResource.registerResource(THEME, "/uitheme"), "theme failed to register"

def read(p):
    f = QFile(p); f.open(QFile.ReadOnly); d = bytes(f.readAll()); f.close(); return d.decode()

cfg = json.loads(read(":/uitheme/config.json"))["colors"]
pal = app.palette()
roles = {k.split(".")[1]: v for k, v in cfg.items() if k.startswith("Palette.")}
for name, val in roles.items():
    group = QPalette.Disabled if name.endswith("Disabled") else QPalette.All
    role = getattr(QPalette.ColorRole, name.replace("Disabled", ""))
    pal.setColor(group, role, QColor(val))
app.setPalette(pal)
app.setStyleSheet(read(":/uitheme/stylesheet.qss"))

def ic(n):
    svg = QSvgRenderer(f":/uitheme/icons/{n}.svg")
    if not svg.isValid():
        raise ValueError(f"Invalid theme icon: {n}")
    pixmap = QPixmap(24, 24)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    svg.render(painter)
    painter.end()
    return QIcon(pixmap)

class ProgressDelegate(QStyledItemDelegate):
    """Mirrors qBittorrent's ProgressBarPainter: dummy QProgressBar with a Fusion proxy style (Windows path)."""
    def __init__(self, parent):
        super().__init__(parent)
        self.bar = QProgressBar()
        self.proxy = QProxyStyle("Fusion")
        self.bar.setStyle(self.proxy)
    def paint(self, p, opt, idx):
        if idx.column() != 2:
            return super().paint(p, opt, idx)
        if opt.state & QStyle.State_Selected:
            p.fillRect(opt.rect, QColor(cfg.get("_sel", "#33381F")))
        o = QStyleOptionProgressBar()
        o.initFrom(self.bar)
        o.rect = opt.rect.adjusted(0, 1, 0, -1)
        o.minimum, o.maximum = 0, 100
        v = int(idx.data(Qt.UserRole)) / 10
        o.progress = int(v)
        o.text = f"{v:.1f}%" if v < 100 else "100%"
        o.textVisible = True
        o.state = opt.state | QStyle.State_Horizontal
        o.palette.setColor(QPalette.Highlight, QColor(cfg["ProgressBar"]))
        p.save(); self.bar.style().drawControl(QStyle.CE_ProgressBar, o, p, self.bar); p.restore()

class PropertiesWidget(QWidget):
    pass

class PiecesBar(QWidget):
    def __init__(self):
        super().__init__(); self.setFixedHeight(22)
    def paintEvent(self, e):
        p = QPainter(self); r = self.rect().adjusted(0, 0, -1, -1)
        p.fillRect(r, QColor(cfg["PiecesBar.MissingPiece"]))
        import random; random.seed(4)
        w = r.width() / 160
        for i in range(160):
            x = random.random()
            c = cfg["PiecesBar.Piece"] if x < .62 else cfg["PiecesBar.PartialPiece"] if x < .7 else None
            if c: p.fillRect(int(i * w), 0, int(w) + 1, r.height(), QColor(c))
        p.setPen(QColor(cfg["PiecesBar.Border"])); p.drawRect(r); p.drawRect(r.adjusted(1, 1, -1, -1))

def main_window():
    w = QMainWindow(); w.resize(1440, 900); w.setWindowTitle("qBittorrent")
    mb = w.menuBar()
    for t in ["&File", "&Edit", "&View", "&Tools", "&Help"]:
        mb.addMenu(t)
    tb = QToolBar(); tb.setIconSize(QSize(24, 24)); tb.setMovable(False); w.addToolBar(tb)
    for n in [("insert-link", "Add magnet"), ("list-add", "Add torrent"), ("list-remove", "Remove"), None,
                 ("torrent-start", "Start"), ("torrent-stop", "Stop"), None,
                 ("go-top", ""), ("go-up", ""), ("go-down", ""), ("go-bottom", ""), None, ("configure", "Options")]:
        if n is None: tb.addSeparator(); continue
        a = tb.addAction(ic(n[0]), n[1])
    tb.setToolButtonStyle(Qt.ToolButtonIconOnly)
    sp = QWidget(); sp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred); sp.setStyleSheet("background: transparent;")
    tb.addWidget(sp)
    le = QLineEdit(); le.setPlaceholderText("Filter torrent names..."); le.addAction(ic("edit-find"), QLineEdit.LeadingPosition)
    tb.addWidget(le)
    tb.addWidget(QLabel("Filter by:"))
    cbx = QComboBox(); cbx.addItems(["Name", "Hash", "Save path"]); tb.addWidget(cbx)
    lk = QToolButton(); lk.setIcon(ic("object-locked")); lk.setPopupMode(QToolButton.MenuButtonPopup)
    lm = QMenu(lk); lm.addAction("Set lock password..."); lk.setMenu(lm); tb.addWidget(lk)

    tabs = QTabWidget(); tabs.setDocumentMode(False)
    w.setCentralWidget(tabs)
    tr = QWidget(); tabs.addTab(tr, ic("folder-remote"), "Transfers (6)")
    tabs.addTab(QWidget(), ic("edit-find"), "Search")
    tabs.addTab(QWidget(), ic("application-rss"), "RSS (3)")
    tabs.addTab(QWidget(), ic("help-contents"), "Execution Log")
    lay = QHBoxLayout(tr); lay.setContentsMargins(8, 8, 8, 8)
    hs = QSplitter(Qt.Horizontal); lay.addWidget(hs)

    side = QWidget(); sl = QVBoxLayout(side); sl.setContentsMargins(0, 0, 6, 0); sl.setSpacing(6)
    def section(title, items, sel=0):
        cb = QCheckBox(title); cb.setChecked(True)
        f = cb.font(); f.setBold(True); cb.setFont(f); sl.addWidget(cb)
        lw = QListWidget(); lw.setIconSize(QSize(18, 18))
        for icon, txt in items: lw.addItem(QListWidgetItem(ic(icon), txt))
        lw.setCurrentRow(sel); lw.setFixedHeight(len(items) * 29 + 10); sl.addWidget(lw)
    section("STATUS", [("filter-all", "All (6)"), ("downloading", "Downloading (2)"), ("uploading", "Seeding (2)"),
                       ("checked-completed", "Completed (3)"), ("torrent-start", "Running (4)"),
                       ("stopped", "Stopped (1)"), ("filter-active", "Active (3)"), ("filter-inactive", "Inactive (3)"),
                       ("filter-stalled", "Stalled (1)"), ("error", "Errored (1)")], 1)
    section("CATEGORIES", [("directory", "All (6)"), ("directory", "Uncategorized (2)"), ("directory", "linux-isos (3)"),
                           ("directory", "datasets (1)")])
    section("TAGS", [("tags", "All (6)"), ("tags", "Untagged (4)"), ("tags", "archive (2)")])
    sl.addStretch(); hs.addWidget(side)

    vs = QSplitter(Qt.Vertical); hs.addWidget(vs); hs.setSizes([250, 1150])
    tv = QTreeWidget(); tv.setRootIsDecorated(False); tv.setAlternatingRowColors(True); tv.setIconSize(QSize(18, 18))
    tv.setHeaderLabels(["Name", "Size", "Progress", "Status", "Seeds", "Peers", "Down Speed", "Up Speed", "ETA", "Ratio"])
    rows = [
        ("downloading", "ubuntu-26.04-desktop-amd64.iso", "6.1 GiB", 624, "Downloading", "412 (1203)", "18 (96)", "14.2 MiB/s", "312 KiB/s", "2m 41s", "0.04", "TransferList.Downloading"),
        ("uploading", "debian-13.2.0-amd64-DVD-1.iso", "3.9 GiB", 1000, "Seeding", "0 (88)", "6 (31)", "0 B/s", "2.4 MiB/s", "∞", "3.21", "TransferList.Uploading"),
        ("stalledDL", "archlinux-2026.12.01-x86_64.iso", "1.4 GiB", 318, "Stalled", "0 (12)", "0 (4)", "0 B/s", "0 B/s", "∞", "0.00", "TransferList.StalledDownloading"),
        ("downloading", "Wikipedia_en_all_maxi_2026-11.zim", "112.4 GiB", 88, "Downloading", "64 (402)", "9 (77)", "9.8 MiB/s", "88 KiB/s", "3h 12m", "0.01", "TransferList.Downloading"),
        ("stopped", "fedora-workstation-43-x86_64.iso", "2.3 GiB", 1000, "Stopped", "0 (41)", "0 (9)", "0 B/s", "0 B/s", "∞", "1.87", "TransferList.StoppedUploading"),
        ("error", "blender-5.0-linux-x64.tar.xz", "412 MiB", 455, "Errored", "0 (0)", "0 (0)", "0 B/s", "0 B/s", "∞", "0.00", "TransferList.Error"),
    ]
    for r in rows:
        it = QTreeWidgetItem(["  " + r[1], r[2], "", r[4], r[5], r[6], r[7], r[8], r[9], r[10]])
        it.setIcon(0, ic(r[0])); it.setData(2, Qt.UserRole, r[3])
        for c in range(10): it.setForeground(c, QColor(cfg[r[11]]))
        tv.addTopLevelItem(it)
    tv.setItemDelegate(ProgressDelegate(tv))
    tv.setColumnWidth(0, 330); tv.setColumnWidth(2, 140)
    for c in range(3, 10): tv.setColumnWidth(c, 92)
    tv.setCurrentItem(tv.topLevelItem(0)); tv.setFocus()
    vs.addWidget(tv)

    props = PropertiesWidget(); pl = QVBoxLayout(props); pl.setContentsMargins(0, 8, 0, 0)
    bar = QHBoxLayout(); bar.setSpacing(8)
    for i, (n, t) in enumerate([("help-about", "General"), ("trackers", "Trackers"), ("peers", "Peers"),
                                ("network-server", "HTTP Sources"), ("directory", "Content"), ("speedometer", "Speed")]):
        b = QPushButton(ic(n), t); b.setCheckable(True); b.setChecked(i == 0); b.setFlat(False); bar.addWidget(b)
    bar.addStretch(); pl.addLayout(bar)
    g = QGroupBox("Progress"); gl = QGridLayout(g)
    gl.addWidget(QLabel("Downloaded:"), 0, 0); gl.addWidget(PiecesBar(), 0, 1); gl.addWidget(QLabel("62.4%"), 0, 2)
    gl.addWidget(QLabel("Availability:"), 1, 0); pb = QProgressBar(); pb.setValue(88); gl.addWidget(pb, 1, 1); gl.addWidget(QLabel("4.88"), 1, 2)
    pl.addWidget(g)
    g2 = QGroupBox("Transfer"); gl2 = QGridLayout(g2)
    for i, (a, b_) in enumerate([("Time Active:", "14m 22s"), ("Downloaded:", "3.8 GiB (3.9 GiB this session)"),
                                  ("Download Speed:", "14.2 MiB/s (11.8 MiB/s avg.)"), ("Share Ratio:", "0.04")]):
        la = QLabel(a); f = la.font(); f.setBold(True); la.setFont(f)
        gl2.addWidget(la, i // 2, (i % 2) * 2); gl2.addWidget(QLabel(b_), i // 2, (i % 2) * 2 + 1)
    pl.addWidget(g2); pl.addStretch()
    vs.addWidget(props); vs.setSizes([430, 330])

    sb = w.statusBar()
    sb.addPermanentWidget(QLabel("DHT: 418 nodes"))
    for n, t in [("connected", ""), ("slow_off", ""), ("downloading", "24.0 MiB/s (6.8 GiB)"), ("uploading", "2.8 MiB/s (1.1 GiB)")]:
        b = QPushButton(ic(n), t); b.setFlat(True); b.setIconSize(QSize(18, 18)); sb.addPermanentWidget(b)
    return w

def options_dialog():
    d = QDialog(); d.resize(1000, 720); d.setWindowTitle("Options")
    lay = QHBoxLayout(d)
    lw = QListWidget(); lw.setIconSize(QSize(26, 26)); lw.setFixedWidth(190)
    for n, t in [("preferences-desktop", "Behavior"), ("download", "Downloads"), ("network-connect", "Connection"),
                 ("speedometer", "Speed"), ("preferences-bittorrent", "BitTorrent"), ("application-rss", "RSS"),
                 ("preferences-webui", "WebUI"), ("preferences-advanced", "Advanced")]:
        lw.addItem(QListWidgetItem(ic(n), t))
    lw.setCurrentRow(3); lay.addWidget(lw)
    right = QVBoxLayout(); lay.addLayout(right)
    g = QGroupBox("Global Rate Limits"); gl = QGridLayout(g)
    gl.addWidget(QLabel("Upload:"), 0, 0); s = QSpinBox(); s.setRange(0, 100000); s.setValue(2048); s.setSuffix(" KiB/s"); gl.addWidget(s, 0, 1)
    gl.addWidget(QLabel("Download:"), 1, 0); s2 = QSpinBox(); s2.setRange(0, 100000); s2.setValue(0); s2.setSpecialValueText("∞"); gl.addWidget(s2, 1, 1)
    gl.setColumnStretch(2, 1); right.addWidget(g)
    g2 = QGroupBox("Alternative Rate Limits"); g2.setCheckable(True); gl2 = QGridLayout(g2)
    cb = QCheckBox("Schedule the use of alternative rate limits"); cb.setChecked(True); gl2.addWidget(cb, 0, 0, 1, 3)
    gl2.addWidget(QLabel("When:"), 1, 0); co = QComboBox(); co.addItems(["Every day", "Weekdays", "Weekends"]); gl2.addWidget(co, 1, 1)
    gl2.addWidget(QLabel("Limit:"), 2, 0); sl = QSlider(Qt.Horizontal); sl.setValue(35); gl2.addWidget(sl, 2, 1)
    gl2.setColumnStretch(2, 1); right.addWidget(g2)
    g3 = QGroupBox("Rate Limits Settings"); gl3 = QVBoxLayout(g3)
    for t, c in [("Apply rate limit to µTP protocol", True), ("Apply rate limit to transport overhead", False),
                 ("Apply rate limit to peers on LAN", False)]:
        x = QCheckBox(t); x.setChecked(c); gl3.addWidget(x)
    r1 = QRadioButton("Prefer TCP"); r2 = QRadioButton("Peer proportional (throttles TCP)"); r2.setChecked(True)
    gl3.addWidget(r1); gl3.addWidget(r2)
    le = QLineEdit("Downloads/torrents"); gl3.addWidget(le)
    right.addWidget(g3); right.addStretch()
    bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.Apply); right.addWidget(bb)
    bb.button(QDialogButtonBox.Ok).setDefault(True)
    return d

def menu_shot():
    m = QMenu()
    for n in [("torrent-start", "Start"), ("torrent-stop", "Stop"), ("torrent-start-forced", "Force Start"), None,
                 ("list-remove", "Remove"), None, ("set-location", "Set location..."), ("edit-rename", "Rename..."),
                 ("tags", "Tags"), None, ("force-recheck", "Force recheck"), ("reannounce", "Force reannounce"),
                 ("edit-copy", "Copy")]:
        if n is None: m.addSeparator()
        else: m.addAction(ic(n[0]), n[1])
    a = m.addAction("Download in sequential order"); a.setCheckable(True); a.setChecked(True)
    m.setActiveAction(m.actions()[1])
    m.setAttribute(Qt.WA_DontShowOnScreen)
    m.adjustSize(); m.show(); app.processEvents()
    return m

w = main_window()
w.setAttribute(Qt.WA_DontShowOnScreen)
w.show()
d = options_dialog()
d.setAttribute(Qt.WA_DontShowOnScreen)
d.show()
m = menu_shot()
for _ in range(5): app.processEvents()
w.grab().save(f"{OUT}/main.png")
d.grab().save(f"{OUT}/options.png")
m.grab().save(f"{OUT}/menu.png")
print("saved")
