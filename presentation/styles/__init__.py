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
    background-color: #0F172A;
    color: #E2E8F0;
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 14px;
}

/* ── Giriş alanları ── */
QLineEdit, QComboBox, QTextEdit {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 10px 16px;
    color: #F1F5F9;
    selection-background-color: #6366F1;
}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 1px solid #6366F1;
    background-color: #1a2540;
}
QComboBox::drop-down { border: none; width: 24px; }
QComboBox QAbstractItemView {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 8px;
    selection-background-color: #6366F1;
    color: #F1F5F9;
}

/* ── Genel butonlar ── */
QPushButton {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 10px 20px;
    color: #E2E8F0;
    font-weight: 600;
    letter-spacing: 0.3px;
}
QPushButton:hover {
    background-color: #273449;
    border: 1px solid #475569;
    color: #F8FAFC;
}
QPushButton:pressed { background-color: #1a2540; }

/* ── Aksiyon butonları ── */
QPushButton#btn_yeni_cihaz, QPushButton#btn_kaydet {
    background-color: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6366F1, stop:1 #8B5CF6);
    color: #FFFFFF;
    border: none;
    font-weight: 700;
}
QPushButton#btn_yeni_cihaz:hover, QPushButton#btn_kaydet:hover {
    background-color: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #4F46E5, stop:1 #7C3AED);
}
QPushButton#btn_sil, QPushButton#btn_iptal {
    background-color: #BE123C;
    color: #FFFFFF;
    border: none;
    font-weight: 700;
}
QPushButton#btn_sil:hover, QPushButton#btn_iptal:hover {
    background-color: #9F1239;
}
QPushButton#btn_bakim {
    background-color: #047857;
    color: #FFFFFF;
    border: none;
    font-weight: 700;
}
QPushButton#btn_bakim:hover { background-color: #065F46; }
QPushButton#btn_durum {
    background-color: #B45309;
    color: #FFFFFF;
    border: none;
    font-weight: 700;
}
QPushButton#btn_durum:hover { background-color: #92400E; }

/* ── Navigasyon butonları ── */
QPushButton#btn_ana_menu, QPushButton#btn_geri {
    background-color: transparent;
    border: 1px solid #334155;
    color: #94A3B8;
    font-weight: 600;
    font-size: 13px;
    border-radius: 8px;
    padding: 8px 20px;
}
QPushButton#btn_ana_menu:hover, QPushButton#btn_geri:hover {
    background-color: #1E293B;
    border: 1px solid #6366F1;
    color: #A5B4FC;
}

/* ── Tablo ── */
QTableWidget {
    background-color: #0F172A;
    alternate-background-color: #172032;
    border: 1px solid #1E293B;
    border-radius: 12px;
    gridline-color: #1a2540;
    color: #CBD5E1;
    selection-background-color: #312E81;
    selection-color: #E0E7FF;
    outline: none;
}
QHeaderView::section {
    background-color: #131F35;
    color: #64748B;
    padding: 12px 8px;
    border: none;
    border-bottom: 2px solid #1E293B;
    border-right: 1px solid #1E293B;
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 1.2px;
    text-transform: uppercase;
}
QTableWidget::item {
    padding: 10px 8px;
    border-bottom: 1px solid #1a2540;
}
QTableWidget::item:hover {
    background-color: #1E3A5F;
    color: #F1F5F9;
}

/* ── Kaydırma çubuğu ── */
QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 6px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background: #334155;
    border-radius: 3px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover { background: #475569; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

/* ── Etiketler ── */
QLabel {
    color: #94A3B8;
    font-weight: 500;
}
QLabel#lbl_baslik {
    color: #F1F5F9;
    font-size: 17px;
    font-weight: 800;
    letter-spacing: 1.5px;
}
QLabel#lbl_cihaz_adi {
    color: #818CF8;
    font-size: 15px;
    font-weight: 700;
}

/* ── Liste widget ── */
QListWidget {
    background-color: #0F172A;
    border: 1px solid #1E293B;
    border-radius: 12px;
    color: #CBD5E1;
    outline: none;
}
QListWidget::item {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 10px;
    margin: 4px;
}
QListWidget::item:hover {
    background-color: #273449;
    border: 1px solid #6366F1;
    color: #F8FAFC;
}
QListWidget::item:selected {
    background-color: #3730A3;
    border: 1px solid #6366F1;
    color: #E0E7FF;
}

/* ── İlerleme diyaloğu ── */
QProgressDialog {
    background-color: #1E293B;
    border: 1px solid #334155;
    border-radius: 12px;
}
"""
