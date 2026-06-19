import sys
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont, QColor, QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QTextEdit, QTabWidget, QGridLayout,
    QMessageBox, QFileDialog, QProgressBar, QStatusBar,
    QFrame, QComboBox, QAbstractItemView, QToolButton,
    QScrollArea, QSizePolicy,
)

from scraper import WebScraper, ScrapeResult


DARK_STYLE = """
QMainWindow {
    background-color: #15172a;
}
QWidget {
    background-color: #15172a;
    color: #e0e0e0;
    font-family: "Segoe UI", "SF Pro Display", "Arial";
}
QGroupBox {
    background-color: #232540;
    border: 1px solid #2d2f54;
    border-radius: 10px;
    margin-top: 12px;
    padding: 20px 16px 16px 16px;
    font-weight: 600;
    color: #c0c4e8;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 8px;
    color: #8b8fc0;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
}
QLineEdit, QTextEdit {
    background-color: #1e203a;
    border: 1px solid #2d2f54;
    border-radius: 6px;
    padding: 10px 14px;
    color: #e0e0e0;
    font-size: 13px;
    selection-background-color: #4a6cf7;
}
QLineEdit:focus, QTextEdit:focus {
    border-color: #4a6cf7;
    background-color: #222548;
}
QComboBox {
    background-color: #1e203a;
    border: 1px solid #2d2f54;
    border-radius: 6px;
    padding: 8px 14px;
    color: #e0e0e0;
    font-size: 13px;
    min-width: 200px;
}
QComboBox:drop-down {
    border: none;
    padding-right: 10px;
}
QComboBox QAbstractItemView {
    background-color: #1e203a;
    border: 1px solid #2d2f54;
    color: #e0e0e0;
    selection-background-color: #4a6cf7;
}
QPushButton {
    background-color: #2d2f54;
    border: none;
    border-radius: 6px;
    padding: 9px 18px;
    color: #c0c4e8;
    font-size: 13px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #3d3f6e;
    color: #ffffff;
}
QPushButton:pressed {
    background-color: #1e203a;
}
QPushButton#btnScrape {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #4a6cf7, stop:1 #3b5de7);
    color: white;
    font-size: 14px;
    font-weight: 700;
    padding: 12px 36px;
    border-radius: 8px;
    min-height: 20px;
}
QPushButton#btnScrape:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #5b7cff, stop:1 #4a6cf7);
}
QPushButton#btnScrape:disabled {
    background: #2d2f54;
    color: #555780;
}
QPushButton#btnDanger {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #e74c3c, stop:1 #c0392b);
    color: white;
}
QPushButton#btnDanger:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #ff5e4a, stop:1 #e74c3c);
}
QPushButton#btnExport {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #27ae60, stop:1 #219a52);
    color: white;
}
QPushButton#btnExport:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #2ecc71, stop:1 #27ae60);
}
QPushButton:disabled {
    background-color: #1e203a;
    color: #3d3f5e;
}
QTableWidget {
    background-color: #181a30;
    border: 1px solid #2d2f54;
    border-radius: 6px;
    gridline-color: #232540;
    selection-background-color: #4a6cf7;
    selection-color: #ffffff;
    font-size: 12px;
}
QHeaderView::section {
    background-color: #232540;
    color: #8b8fc0;
    padding: 8px 12px;
    border: none;
    border-right: 1px solid #2d2f54;
    border-bottom: 1px solid #2d2f54;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
QTabWidget::pane {
    border: 1px solid #2d2f54;
    border-top: none;
    background-color: #181a30;
    border-radius: 0 0 6px 6px;
}
QTabBar::tab {
    background-color: #232540;
    color: #8b8fc0;
    padding: 9px 18px;
    border: 1px solid #2d2f54;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
    font-size: 12px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #181a30;
    color: #ffffff;
    border-bottom-color: #1a1b2e;
}
QTabBar::tab:hover {
    color: #c0c4e8;
}
QStatusBar {
    background-color: #13142a;
    border-top: 1px solid #2d2f54;
    color: #8b8fc0;
    font-size: 12px;
}
QStatusBar::item { border: none; }
QScrollBar:vertical {
    background: #1a1b2e;
    width: 10px;
    border: none;
}
QScrollBar::handle:vertical {
    background: #2d2f54;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #3d3f6e; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: #1a1b2e;
    height: 10px;
    border: none;
}
QScrollBar::handle:horizontal {
    background: #2d2f54;
    border-radius: 5px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover { background: #3d3f6e; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QProgressBar {
    border: none;
    border-radius: 4px;
    text-align: center;
    background-color: #232540;
    color: transparent;
    height: 4px;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #4a6cf7, stop:1 #00d4aa);
    border-radius: 4px;
}
QLabel#phaseLabel {
    color: #00d4aa;
    font-size: 12px;
    font-weight: 600;
}
QLabel#sectionTitle {
    color: #ffffff;
    font-size: 14px;
    font-weight: 700;
}
QLabel#mutedLabel {
    color: #7479a8;
    font-size: 11px;
}
QToolButton {
    background-color: transparent;
    border: 1px solid #35385f;
    border-radius: 5px;
    color: #aeb3dc;
    padding: 5px 10px;
    font-size: 11px;
    font-weight: 600;
}
QToolButton:hover { background-color: #2d2f54; color: white; }
QFrame#card {
    background-color: #232540;
    border: 1px solid #2d2f54;
    border-radius: 10px;
    padding: 16px;
}
"""


class ScrapeWorker(QThread):
    finished = Signal(ScrapeResult)
    progress = Signal(str)
    failed = Signal(str)

    def __init__(self, url, selector, attribute, mode, table_selector, selectors_dict):
        super().__init__()
        self.url = url
        self.selector = selector
        self.attribute = attribute
        self.mode = mode
        self.table_selector = table_selector
        self.selectors_dict = selectors_dict

    def run(self):
        try:
            scraper = WebScraper()
            self.progress.emit("Menyiapkan mesin pemindaian...")
            if self.mode == "Auto":
                self.progress.emit("Full auto recon - menjalankan 14 fase")
                result = scraper.scrape_auto(self.url)
                self.progress.emit(f"Selesai - {result.total_items} temuan")
            elif self.mode == "Table":
                result = scraper.scrape_table(self.url, self.table_selector)
            elif self.mode == "Multiple":
                result = scraper.scrape_multiple(self.url, self.selectors_dict)
            else:
                result = scraper.scrape(self.url, self.selector, self.attribute or None)
            self.finished.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))


class CategoryFilter(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.addItem("Semua kategori")
        self.addItems([
            "Page Intelligence", "Technology Stack", "Content Extraction",
            "Link Discovery", "Asset Discovery", "Contact Intelligence",
            "Social Media Intelligence", "Username Harvesting",
            "Credential Attack Surface", "API & Endpoint Discovery",
            "Hidden Data Mining", "WHOIS Intelligence", "DNS Enumeration",
            "OS Fingerprinting", "Security Headers", "Port Scanning",
            "SSL/TLS Audit", "Directory Discovery", "Misconfiguration",
            "CVE Intelligence", "Vulnerability Assessment",
            "Search Engine Dorking", "Attack Surface Summary",
        ])


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("WebScraper Recon Pro")
        # The workspace keeps a practical design width and becomes horizontally
        # scrollable when the window is narrower than that width.
        self.setMinimumSize(640, 520)
        self.resize(1280, 820)
        self.setWindowIcon(QIcon())
        self.scraped_data: list[dict] = []
        self.all_auto_data: list[dict] = []
        self.worker = None
        self.active_mode = "Auto"
        self._setup_ui()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main = QVBoxLayout(central)
        main.setSpacing(0)
        main.setContentsMargins(0, 0, 0, 0)

        # Header
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1c1e38, stop:0.55 #232540, stop:1 #1a1c34);
                border: none;
                border-bottom: 1px solid #2d2f54;
            }
        """)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(22, 12, 22, 12)
        h_layout.setSpacing(12)

        title = QLabel("WebScraper Recon Pro")
        title.setStyleSheet("font-size: 20px; font-weight: 800; color: #ffffff; background: transparent;")
        h_layout.addWidget(title)

        subtitle = QLabel("v2.1  /  Web data & reconnaissance workspace")
        subtitle.setStyleSheet("font-size: 11px; color: #777ca9; background: transparent;")
        h_layout.addWidget(subtitle)
        h_layout.addStretch()

        self.status_indicator = QLabel("READY")
        self.status_indicator.setStyleSheet("font-size: 11px; color: #40d98b; font-weight: 700; background: #17382f; border: 1px solid #245644; border-radius: 10px; padding: 4px 10px;")
        h_layout.addWidget(self.status_indicator)

        main.addWidget(header)

        # Workspace
        body = QWidget()
        body.setObjectName("workspace")
        body.setMinimumWidth(900)
        body.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(18, 14, 18, 12)
        body_layout.setSpacing(10)

        # Target and mode card
        input_card = QFrame()
        input_card.setObjectName("card")
        input_layout = QVBoxLayout(input_card)
        input_layout.setContentsMargins(16, 12, 16, 14)
        input_layout.setSpacing(8)

        input_header = QHBoxLayout()
        input_title = QLabel("TARGET & MODE")
        input_title.setObjectName("sectionTitle")
        input_header.addWidget(input_title)

        self.phase_label = QLabel("")
        self.phase_label.setObjectName("phaseLabel")
        self.phase_label.hide()
        input_header.addStretch()
        input_header.addWidget(self.phase_label)
        input_layout.addLayout(input_header)

        url_input_row = QHBoxLayout()
        url_input_row.setSpacing(10)
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://target.example")
        self.url_input.setClearButtonEnabled(True)
        self.url_input.setMinimumHeight(42)
        url_input_row.addWidget(self.url_input, 1)

        self.scrape_btn = QPushButton("START SCAN")
        self.scrape_btn.setObjectName("btnScrape")
        self.scrape_btn.setMinimumWidth(168)
        self.scrape_btn.setMinimumHeight(42)
        url_input_row.addWidget(self.scrape_btn)
        input_layout.addLayout(url_input_row)

        self.mode_tabs = QTabWidget()
        self.mode_tabs.setDocumentMode(True)
        self._create_auto_tab()
        self._create_simple_tab()
        self._create_table_tab()
        self._create_multi_tab()
        self.mode_tabs.setMinimumHeight(116)
        self.mode_tabs.setMaximumHeight(148)
        input_layout.addWidget(self.mode_tabs)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.hide()
        input_layout.addWidget(self.progress_bar)

        body_layout.addWidget(input_card)

        # Results card: contextual controls stay attached to the table.
        results_card = QFrame()
        results_card.setObjectName("card")
        results_layout = QVBoxLayout(results_card)
        results_layout.setContentsMargins(12, 10, 12, 10)
        results_layout.setSpacing(8)

        results_header = QHBoxLayout()
        results_header.setSpacing(8)
        results_title = QLabel("RESULTS")
        results_title.setObjectName("sectionTitle")
        results_header.addWidget(results_title)

        self.item_count_label = QLabel("Belum ada data")
        self.item_count_label.setObjectName("mutedLabel")
        results_header.addWidget(self.item_count_label)
        results_header.addStretch()

        self.filter_combo = CategoryFilter()
        self.filter_combo.currentTextChanged.connect(self._filter_results)
        self.filter_combo.setMinimumWidth(210)
        self.filter_combo.setEnabled(False)
        results_header.addWidget(self.filter_combo)

        self.clear_btn = QPushButton("CLEAR RESULTS")
        self.clear_btn.setObjectName("btnDanger")
        self.clear_btn.setEnabled(False)
        results_header.addWidget(self.clear_btn)
        results_layout.addLayout(results_header)

        self.result_table = QTableWidget()
        self.result_table.setAlternatingRowColors(False)
        self.result_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.result_table.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.result_table.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.result_table.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.result_table.setWordWrap(False)
        self.result_table.horizontalHeader().setStretchLastSection(False)
        self.result_table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.result_table.setShowGrid(True)
        self.result_table.setStyleSheet("""
            QTableWidget { background-color: #181a30; alternate-background-color: #1e203a; }
            QTableWidget::item { padding: 6px 8px; }
            QTableWidget::item:selected { background-color: #4a6cf7; color: #ffffff; }
        """)
        self.result_table.setMinimumHeight(150)
        results_layout.addWidget(self.result_table, 1)

        actions_row = QHBoxLayout()
        actions_hint = QLabel("Pilih baris untuk menyalin data, atau ekspor seluruh hasil.")
        actions_hint.setObjectName("mutedLabel")
        actions_row.addWidget(actions_hint)
        actions_row.addStretch()

        self.export_csv_btn = QPushButton("EXPORT CSV")
        self.export_csv_btn.setObjectName("btnExport")
        self.export_csv_btn.setEnabled(False)
        self.export_csv_btn.clicked.connect(lambda: self.export_data("csv"))
        actions_row.addWidget(self.export_csv_btn)

        self.export_json_btn = QPushButton("EXPORT JSON")
        self.export_json_btn.setObjectName("btnExport")
        self.export_json_btn.setEnabled(False)
        self.export_json_btn.clicked.connect(lambda: self.export_data("json"))
        actions_row.addWidget(self.export_json_btn)
        results_layout.addLayout(actions_row)
        body_layout.addWidget(results_card, 1)

        # Collapsible console
        log_card = QFrame()
        log_card.setObjectName("card")
        log_layout = QVBoxLayout(log_card)
        log_layout.setContentsMargins(12, 7, 12, 8)
        log_layout.setSpacing(6)

        log_header = QHBoxLayout()
        log_label = QLabel("ACTIVITY LOG")
        log_label.setObjectName("sectionTitle")
        log_header.addWidget(log_label)

        log_header.addStretch()
        self.log_clear_btn = QToolButton()
        self.log_clear_btn.setText("CLEAR LOG")
        self.log_clear_btn.clicked.connect(self.log_output_clear)
        log_header.addWidget(self.log_clear_btn)
        self.log_toggle_btn = QToolButton()
        self.log_toggle_btn.setText("HIDE")
        self.log_toggle_btn.clicked.connect(self.toggle_log)
        log_header.addWidget(self.log_toggle_btn)
        log_layout.addLayout(log_header)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setFixedHeight(72)
        self.log_output.setPlaceholderText("Aktivitas pemindaian akan muncul di sini.")
        self.log_output.setStyleSheet("""
            QTextEdit {
                background-color: #13142a;
                border: 1px solid #2d2f54;
                border-radius: 4px;
                color: #6b6fa0;
                font-family: "Consolas", "Cascadia Code", monospace;
                font-size: 11px;
                padding: 8px;
            }
        """)
        log_layout.addWidget(self.log_output)
        body_layout.addWidget(log_card)

        self.workspace_scroll = QScrollArea()
        self.workspace_scroll.setObjectName("workspaceScroll")
        self.workspace_scroll.setWidgetResizable(True)
        self.workspace_scroll.setFrameShape(QFrame.NoFrame)
        self.workspace_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.workspace_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.workspace_scroll.setWidget(body)
        self.workspace_scroll.setStyleSheet("""
            QScrollArea#workspaceScroll { border: none; background: #15172a; }
            QScrollArea#workspaceScroll > QWidget > QWidget { background: #15172a; }
        """)
        main.addWidget(self.workspace_scroll, 1)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar_label = QLabel("Ready for target input")
        self.status_bar.addWidget(self.status_bar_label, 1)

        # ─── Connections ───
        self.scrape_btn.clicked.connect(self.start_scrape)
        self.clear_btn.clicked.connect(self.clear_results)
        self.url_input.returnPressed.connect(self.start_scrape)

    # ───────── TAB CREATORS ─────────

    def _create_auto_tab(self):
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(14, 10, 14, 8)
        layout.setSpacing(4)

        desc = QLabel(
            "Pemindaian otomatis: satu URL untuk 14 fase pengumpulan informasi."
        )
        desc.setStyleSheet("color: #c0c4e8; font-size: 13px; font-weight: 600; background: transparent;")
        layout.addWidget(desc)

        phases = QLabel(
            "Page & technology  /  Content, link & asset  /  Contact, social & username  /  Form, API & hidden data\n"
            "WHOIS, DNS, OS & port  /  Directory & SSL/TLS  /  CVE, vulnerability & attack surface"
        )
        phases.setStyleSheet("color: #6b6fa0; font-size: 11px; background: transparent; padding: 4px 0;")
        layout.addWidget(phases)

        layout.addStretch()
        self.mode_tabs.addTab(tab, "FULL AUTO")

    def _create_simple_tab(self):
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QGridLayout(tab)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setHorizontalSpacing(10)
        layout.setVerticalSpacing(6)

        layout.addWidget(QLabel("CSS Selector"), 0, 0)
        self.selector_input = QLineEdit()
        self.selector_input.setPlaceholderText(".product-title, #price, h1")
        layout.addWidget(self.selector_input, 0, 1)

        layout.addWidget(QLabel("Attribute (optional)"), 1, 0)
        self.attr_input = QLineEdit()
        self.attr_input.setPlaceholderText("href, src, data-id (leave empty for text)")
        layout.addWidget(self.attr_input, 1, 1)

        for i in range(layout.count()):
            w = layout.itemAt(i).widget()
            if isinstance(w, QLabel):
                w.setStyleSheet("color: #8b8fc0; font-size: 11px; font-weight: 600; background: transparent;")

        self.mode_tabs.addTab(tab, "CUSTOM SELECTOR")

    def _create_table_tab(self):
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QGridLayout(tab)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(8)

        layout.addWidget(QLabel("Table Selector"), 0, 0)
        self.table_selector_input = QLineEdit()
        self.table_selector_input.setPlaceholderText("table, .data-table, #products")
        layout.addWidget(self.table_selector_input, 0, 1)

        layout.addWidget(QLabel("Auto-extracts all rows/columns from HTML tables"), 1, 0, 1, 2)

        for i in range(layout.count()):
            w = layout.itemAt(i).widget()
            if isinstance(w, QLabel):
                w.setStyleSheet("color: #8b8fc0; font-size: 11px; font-weight: 600; background: transparent;")

        self.mode_tabs.addTab(tab, "TABLE EXTRACT")

    def _create_multi_tab(self):
        tab = QWidget()
        tab.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(14, 7, 14, 7)
        layout.setSpacing(5)

        layout.addWidget(QLabel("One selector per line: name=selector"))
        self.multi_input = QTextEdit()
        self.multi_input.setPlaceholderText(
            "titles=h2.product-title\nprices=span.price\nlinks=a.product-link"
        )
        self.multi_input.setMaximumHeight(54)
        self.multi_input.setStyleSheet("QTextEdit { background-color: #1e203a; border: 1px solid #2d2f54; border-radius: 4px; color: #e0e0e0; }")
        layout.addWidget(self.multi_input)
        for i in range(layout.count()):
            w = layout.itemAt(i).widget()
            if isinstance(w, QLabel):
                w.setStyleSheet("color: #8b8fc0; font-size: 11px; font-weight: 600; background: transparent;")
        self.mode_tabs.addTab(tab, "MULTI SELECTOR")

    # ───────── CORE LOGIC ─────────

    def log(self, msg: str, status: str = ""):
        self.log_output.append(msg)
        if status:
            self.status_bar_label.setText(status)

    def log_output_clear(self):
        self.log_output.clear()

    def toggle_log(self):
        visible = self.log_output.isVisible()
        self.log_output.setVisible(not visible)
        self.log_toggle_btn.setText("SHOW" if visible else "HIDE")

    def _set_controls_enabled(self, enabled: bool):
        self.url_input.setEnabled(enabled)
        self.mode_tabs.setEnabled(enabled)
        self.scrape_btn.setEnabled(enabled)

    def _set_status(self, text: str, color: str, background: str, border: str):
        self.status_indicator.setText(text)
        self.status_indicator.setStyleSheet(
            f"font-size: 11px; color: {color}; font-weight: 700; "
            f"background: {background}; border: 1px solid {border}; "
            "border-radius: 10px; padding: 4px 10px;"
        )

    def start_scrape(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Input belum lengkap", "Masukkan URL target terlebih dahulu.")
            self.url_input.setFocus()
            return

        modes = ["Auto", "Simple", "Table", "Multiple"]
        mode = modes[self.mode_tabs.currentIndex()]

        selector = self.selector_input.text().strip() if hasattr(self, 'selector_input') else ""
        attribute = self.attr_input.text().strip() if hasattr(self, 'attr_input') else ""
        table_selector = self.table_selector_input.text().strip() if hasattr(self, 'table_selector_input') else ""
        multi_text = self.multi_input.toPlainText().strip() if hasattr(self, 'multi_input') else ""

        if mode == "Simple" and not selector:
            QMessageBox.warning(self, "Input Error", "Enter a CSS selector")
            return
        if mode == "Table" and not table_selector:
            QMessageBox.warning(self, "Input Error", "Enter a table selector")
            return
        if mode == "Multiple" and not multi_text:
            QMessageBox.warning(self, "Input Error", "Enter selectors (name=selector per line)")
            return

        selectors_dict = {}
        if mode == "Multiple":
            for line in multi_text.splitlines():
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    selectors_dict[k.strip()] = v.strip()
            if not selectors_dict:
                QMessageBox.warning(self, "Input Error", "Invalid format. Use: name=selector")
                return

        self.active_mode = mode
        self.filter_combo.setEnabled(False)
        self.phase_label.setText("Menyiapkan pemindaian...")
        self.phase_label.show()
        self._set_controls_enabled(False)
        self.progress_bar.show()
        self._set_status("SCANNING", "#f6bd60", "#3b311c", "#5b4822")
        self.log(f"[{mode}] Scan dimulai: {url}", f"Scanning: {url}")

        self.worker = ScrapeWorker(url, selector, attribute, mode, table_selector, selectors_dict)
        self.worker.progress.connect(self.phase_label.setText)
        self.worker.finished.connect(self.on_finished)
        self.worker.failed.connect(self.on_worker_failed)
        self.worker.start()

    def on_finished(self, result: ScrapeResult):
        self.progress_bar.hide()
        self._set_controls_enabled(True)
        self.phase_label.hide()

        is_auto = self.active_mode == "Auto"

        if result.error and not result.data:
            self.log(f"✗ ERROR: {result.error}", "Scan failed")
            self._set_status("FAILED", "#ff8178", "#402321", "#66322e")
            if is_auto:
                QMessageBox.warning(self, "Scan Incomplete", f"Some phases failed:\n{result.error}")
            else:
                QMessageBox.critical(self, "Error", result.error)
                return
        elif result.error and result.data:
            self.log(f"⚠ Partial: {result.error}", "Partial results")

        self.scraped_data = result.data
        self.all_auto_data = result.data if is_auto else []

        self.filter_combo.setEnabled(is_auto and bool(result.data))
        if is_auto:
            self.filter_combo.setCurrentText("Semua kategori")

        if not result.data:
            self.log("No data collected.", "No results")
            self.result_table.setRowCount(0)
            self.result_table.setColumnCount(0)
            self.export_csv_btn.setEnabled(False)
            self.export_json_btn.setEnabled(False)
            self.clear_btn.setEnabled(False)
            self.item_count_label.setText("0 items")
            self._set_status("NO DATA", "#ff8178", "#402321", "#66322e")
            return

        self._populate_table(result.data)
        self.export_csv_btn.setEnabled(True)
        self.export_json_btn.setEnabled(True)
        self.clear_btn.setEnabled(True)

        self.item_count_label.setText(f"{result.total_items} temuan")
        self._set_status("COMPLETE", "#40d98b", "#17382f", "#245644")
        self.log(f"Scan selesai: {result.total_items} temuan", f"Done: {result.total_items} findings")

    def on_worker_failed(self, error: str):
        self.progress_bar.hide()
        self.phase_label.hide()
        self._set_controls_enabled(True)
        self._set_status("FAILED", "#ff8178", "#402321", "#66322e")
        self.log(f"ERROR: {error}", "Scan failed")
        QMessageBox.critical(self, "Pemindaian gagal", error)

    def _populate_table(self, data: list[dict]):
        if not data:
            return
        headers = list(dict.fromkeys(key for row in data for key in row.keys()))
        display_names = {
            "category": "CATEGORY", "type": "TYPE", "value": "VALUE",
            "text": "TEXT", "href": "URL", "src": "SOURCE", "extra": "DETAILS",
        }
        display = [display_names.get(h, h.upper()) for h in headers]
        self.result_table.setColumnCount(len(headers))
        self.result_table.setHorizontalHeaderLabels(display)
        self.result_table.setRowCount(len(data))

        for row_idx, row_data in enumerate(data):
            for col_idx, key in enumerate(headers):
                val = str(row_data.get(key, ""))
                item = QTableWidgetItem(val)
                item.setToolTip(val)
                item.setForeground(QColor("#e0e0e0"))
                # Color-code categories
                if key == "category":
                    cat = val.lower()
                    if "danger" in cat or "credential" in cat or "attack" in cat or "security" in cat:
                        item.setForeground(QColor("#e74c3c"))
                    elif "vulnerability" in cat or "cve" in cat or "misconfig" in cat or "hidden" in cat:
                        item.setForeground(QColor("#f39c12"))
                    elif "whois" in cat or "dns" in cat or "fingerprint" in cat or "ssl" in cat or "port" in cat:
                        item.setForeground(QColor("#4a6cf7"))
                    elif "social" in cat or "contact" in cat or "username" in cat:
                        item.setForeground(QColor("#9b59b6"))
                    elif "api" in cat or "endpoint" in cat:
                        item.setForeground(QColor("#1abc9c"))
                    else:
                        item.setForeground(QColor("#e0e0e0"))
                elif key == "type":
                    typ = val.lower()
                    if "missing" in typ or "danger" in typ or "exposed" in typ:
                        item.setForeground(QColor("#e74c3c"))
                    elif "found" in typ or "open" in typ:
                        item.setForeground(QColor("#f39c12"))
                    elif "potential" in typ:
                        item.setForeground(QColor("#e67e22"))
                self.result_table.setItem(row_idx, col_idx, item)

        self.result_table.resizeColumnsToContents()
        # Keep columns readable. The table's horizontal scrollbar handles rows
        # whose combined width is larger than the available viewport.
        for c in range(self.result_table.columnCount()):
            width = self.result_table.columnWidth(c)
            self.result_table.setColumnWidth(c, max(120, min(width, 520)))

    def _filter_results(self, category: str):
        if not self.all_auto_data:
            return
        data = self.all_auto_data if category == "Semua kategori" else [d for d in self.all_auto_data if d.get("category") == category]
        self._populate_table(data)
        self.item_count_label.setText(f"{len(data)} temuan / {category}")

    def export_data(self, fmt: str):
        if not self.scraped_data:
            return
        filt = {"csv": "CSV Files (*.csv)", "json": "JSON Files (*.json)"}
        fp, _ = QFileDialog.getSaveFileName(self, f"Export as {fmt.upper()}", "", filt.get(fmt, "All (*)"))
        if not fp:
            return
        try:
            s = WebScraper()
            if fmt == "csv":
                s.export_csv(self.scraped_data, fp)
            else:
                s.export_json(self.scraped_data, fp)
            self.log(f"Export berhasil: {Path(fp).name}", f"Exported: {Path(fp).name}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", str(e))

    def clear_results(self):
        self.scraped_data = []
        self.all_auto_data = []
        self.result_table.setRowCount(0)
        self.result_table.setColumnCount(0)
        self.export_csv_btn.setEnabled(False)
        self.export_json_btn.setEnabled(False)
        self.clear_btn.setEnabled(False)
        self.filter_combo.setEnabled(False)
        self.filter_combo.setCurrentText("Semua kategori")
        self.item_count_label.setText("Belum ada data")
        self._set_status("READY", "#40d98b", "#17382f", "#245644")
        self.log("Hasil dibersihkan.", "Ready")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_STYLE)

    font = QFont("Segoe UI", 10)
    app.setFont(font)

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
