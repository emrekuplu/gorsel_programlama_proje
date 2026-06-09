DARK_THEME = """
QMainWindow, QDialog, QWidget {
    background-color: #000000;
    color: #FAFAFA;
    font-family: "SF Pro Display", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
}

/* ── Giriş alanları ── */
QLineEdit, QComboBox, QTextEdit {
    background-color: #0A0A0A;
    border: 1px solid #222222;
    border-radius: 6px;
    padding: 10px 14px;
    color: #FAFAFA;
    selection-background-color: #333333;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #555555;
    background-color: #111111;
}
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background-color: #0A0A0A;
    border: 1px solid #222222;
    border-radius: 6px;
    selection-background-color: #333333;
    color: #FAFAFA;
}

/* ── Genel butonlar ── */
QPushButton {
    background-color: #0A0A0A;
    border: 1px solid #222222;
    border-radius: 6px;
    padding: 10px 16px;
    color: #E4E4E7;
    font-weight: 400;
    letter-spacing: 0.5px;
}
QPushButton:hover {
    background-color: #111111;
    border: 1px solid #444444;
    color: #FFFFFF;
}
QPushButton:pressed { background-color: #000000; }

/* ── Aksiyon butonları ── */
QPushButton#btn_yeni_cihaz, QPushButton#btn_kaydet {
    background-color: #FAFAFA;
    color: #000000;
    border: 1px solid #FAFAFA;
    font-weight: 500;
}
QPushButton#btn_yeni_cihaz:hover, QPushButton#btn_kaydet:hover {
    background-color: #D4D4D8;
}
QPushButton#btn_sil, QPushButton#btn_iptal {
    background-color: transparent;
    color: #F87171;
    border: 1px solid #450A0A;
    font-weight: 500;
}
QPushButton#btn_sil:hover, QPushButton#btn_iptal:hover {
    background-color: #450A0A;
}
QPushButton#btn_bakim {
    background-color: transparent;
    color: #34D399;
    border: 1px solid #064E3B;
    font-weight: 500;
}
QPushButton#btn_bakim:hover { background-color: #064E3B; }
QPushButton#btn_durum {
    background-color: transparent;
    color: #FBBF24;
    border: 1px solid #78350F;
    font-weight: 500;
}
QPushButton#btn_durum:hover { background-color: #78350F; }

/* ── Navigasyon butonları (Ana Menü / Geri) ── */
QPushButton#btn_ana_menu, QPushButton#btn_geri {
    background-color: transparent;
    border: none;
    color: #A1A1AA;
    font-weight: 400;
    font-size: 13px;
    border-radius: 6px;
    padding: 8px 16px;
}
QPushButton#btn_ana_menu:hover, QPushButton#btn_geri:hover {
    background-color: #111111;
    color: #FAFAFA;
}

/* ── Tablo ── */
QTableWidget {
    background-color: #000000;
    alternate-background-color: #050505;
    border: 1px solid #1C1C1C;
    border-radius: 8px;
    gridline-color: #111111;
    color: #D4D4D8;
    selection-background-color: #111111;
    selection-color: #FAFAFA;
    outline: none;
}
QHeaderView::section {
    background-color: #050505;
    color: #71717A;
    padding: 12px 8px;
    border: none;
    border-bottom: 1px solid #222222;
    border-right: 1px solid #1C1C1C;
    font-weight: 500;
    font-size: 11px;
    letter-spacing: 1px;
    text-transform: uppercase;
}
QTableWidget::item {
    padding: 10px 8px;
    border-bottom: 1px solid #111111;
}
QTableWidget::item:hover {
    background-color: #0A0A0A;
    color: #FAFAFA;
}

/* ── Kaydırma çubuğu ── */
QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 4px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #333333;
    border-radius: 2px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover { background: #555555; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }

QScrollBar:horizontal {
    border: none;
    background: transparent;
    height: 4px;
    margin: 0px;
}
QScrollBar::handle:horizontal {
    background: #333333;
    border-radius: 2px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover { 
    background: #555555; 
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: none; }

/* ── Etiketler ── */
QLabel {
    color: #A1A1AA;
    font-weight: 400;
}
QLabel#lbl_baslik {
    color: #FAFAFA;
    font-size: 16px;
    font-weight: 500;
    letter-spacing: 1px;
}
QLabel#lbl_cihaz_adi {
    color: #E4E4E7;
    font-size: 14px;
    font-weight: 400;
}

/* ── Liste widget ── */
QListWidget {
    background-color: #000000;
    border: 1px solid #1C1C1C;
    border-radius: 8px;
    color: #D4D4D8;
    outline: none;
}
QListWidget::item {
    background-color: #0A0A0A;
    border: 1px solid #222222;
    border-radius: 6px;
    padding: 10px;
    margin: 4px;
}
QListWidget::item:hover {
    background-color: #111111;
    border: 1px solid #444444;
    color: #FAFAFA;
}
QListWidget::item:selected {
    background-color: #1A1A1A;
    border: 1px solid #FAFAFA;
    color: #FAFAFA;
}

/* ── İlerleme diyaloğu ── */
QProgressDialog {
    background-color: #0A0A0A;
    border: 1px solid #222222;
    border-radius: 8px;
}
"""
