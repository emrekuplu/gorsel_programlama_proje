"""
presentation/styles/dark_theme.py
==================================
Onion Architecture — Presentation Katmanı: Tema / Stil Tanımları

Tema, yalnızca UI katmanına ait bir detaydır.
Bu dosya presentation/ altında yaşar; diğer katmanlar bunu import etmez.

NOT: Önceden kök dizindeki temalar.py bu dosyaya taşındı.
"""

DARK_THEME = """
QMainWindow, QDialog, QWidget {
    background-color: #FFF0F5; /* LavenderBlush - Çok açık pembe */
    color: #4A154B; /* Koyu morumsu gri metin */
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 14px;
}

/* ── Giriş alanları ── */
QLineEdit, QComboBox, QTextEdit {
    background-color: #FFFFFF;
    border: 1px solid #FFB6C1;
    border-radius: 10px;
    padding: 10px 16px;
    color: #333333;
    selection-background-color: #FF69B4;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #FF1493;
    background-color: #FFF9FA;
}
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #FFB6C1;
    border-radius: 8px;
    selection-background-color: #FF69B4;
    color: #333333;
}

/* ── Genel butonlar ── */
QPushButton {
    background-color: #FFC0CB; /* Pink */
    border: 1px solid #FFB6C1;
    border-radius: 10px;
    padding: 10px 20px;
    color: #4A154B;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #FFB6C1;
    border: 1px solid #FF69B4;
    color: #000000;
}
QPushButton:pressed { background-color: #FF82AB; }

/* ── Aksiyon butonları ── */
QPushButton#btn_yeni_cihaz, QPushButton#btn_kaydet {
    background-color: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #FF69B4, stop:1 #FF1493);
    color: #FFFFFF;
    border: none;
    font-weight: 700;
}
QPushButton#btn_yeni_cihaz:hover, QPushButton#btn_kaydet:hover {
    background-color: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #FF1493, stop:1 #C71585);
}
QPushButton#btn_sil, QPushButton#btn_iptal {
    background-color: #FF4500; /* Oranj-Kırmızı (Pembe ile uyumlu canlı renk) */
    color: #FFFFFF;
    border: none;
    font-weight: 700;
}
QPushButton#btn_sil:hover, QPushButton#btn_iptal:hover {
    background-color: #CD3700;
}
QPushButton#btn_bakim {
    background-color: #DB7093; /* PaleVioletRed */
    color: #FFFFFF;
    border: none;
    font-weight: 700;
}
QPushButton#btn_bakim:hover { background-color: #C71585; }

/* ── Navigasyon butonları ── */
QPushButton#btn_ana_menu, QPushButton#btn_geri {
    background-color: transparent;
    border: 1px solid #FFB6C1;
    color: #C71585;
    font-weight: 600;
    font-size: 13px;
    border-radius: 8px;
    padding: 8px 20px;
}
QPushButton#btn_ana_menu:hover, QPushButton#btn_geri:hover {
    background-color: #FFF0F5;
    border: 1px solid #FF1493;
    color: #FF1493;
}

/* ── Tablo ── */
QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #FFF9FA;
    border: 1px solid #FFB6C1;
    border-radius: 12px;
    gridline-color: #FFECF0;
    color: #333333;
    selection-background-color: #FFB6C1;
    selection-color: #000000;
    outline: none;
}
QHeaderView::section {
    background-color: #FFB6C1;
    color: #4A154B;
    padding: 12px 8px;
    border: none;
    border-bottom: 2px solid #FF69B4;
    border-right: 1px solid #FFD1DC;
    font-weight: 700;
    font-size: 11px;
    text-transform: uppercase;
}
QTableWidget::item {
    padding: 10px 8px;
    border-bottom: 1px solid #FFECF0;
}
QTableWidget::item:hover {
    background-color: #FFF0F5;
    color: #C71585;
}

/* ── Kaydırma çubuğu ── */
QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 6px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #FFB6C1;
    border-radius: 3px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover { background: #FF69B4; }

/* ── Etiketler ── */
QLabel {
    color: #4A154B;
    font-weight: 500;
}
QLabel#lbl_baslik {
    color: #C71585;
    font-size: 17px;
    font-weight: 800;
    letter-spacing: 1.5px;
}
QLabel#lbl_cihaz_adi {
    color: #FF1493;
    font-size: 15px;
    font-weight: 700;
}

/* ── Liste widget ── */
QListWidget {
    background-color: #FFFFFF;
    border: 1px solid #FFB6C1;
    border-radius: 12px;
    color: #333333;
    outline: none;
}
QListWidget::item {
    background-color: #FFF9FA;
    border: 1px solid #FFD1DC;
    border-radius: 8px;
    padding: 10px;
    margin: 4px;
}
QListWidget::item:hover {
    background-color: #FFF0F5;
    border: 1px solid #FF69B4;
    color: #C71585;
}
QListWidget::item:selected {
    background-color: #FFC0CB;
    border: 1px solid #FF69B4;
    color: #000000;
}

/* ── İlerleme diyaloğu ── */
QProgressDialog {
    background-color: #FFF0F5;
    border: 1px solid #FFB6C1;
    border-radius: 12px;
}
"""
