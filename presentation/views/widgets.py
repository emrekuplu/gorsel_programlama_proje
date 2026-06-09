"""
presentation/views/widgets.py
================================
Onion Architecture — Presentation Katmanı: Ana Widget Bileşenleri

Bu modüldeki widget'lar artık HardwareService'e doğrudan bağımlı değil.
Tüm veri okuma ve yazma işlemleri ServiceBridge üzerinden Signal/Slot ile yapılır.

Bağımlılık Kuralı:
    ✅  widget → ServiceBridge (presentation içi — uygun)
    ✅  widget → domain.models (salt tip referansı — uygun)
    ❌  widget → HardwareService  (DOĞRUDAN ÇAĞRI — artık YOK)
    ❌  widget → infrastructure.* veya sqlite3 (ASLA)
"""

import os
from PyQt5.QtWidgets import (
    QWidget, QTableWidgetItem, QMessageBox, QHeaderView,
    QProgressDialog, QListWidgetItem, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QToolButton, QFrame, QSizePolicy
)
from PyQt5.QtGui import QIcon, QColor, QFont
from PyQt5 import uic
from PyQt5.QtCore import Qt, pyqtSlot, QSize

from presentation.service_bridge import ServiceBridge
from presentation.workers.stats_worker import StatsWorker
from presentation.views.dialogs import (
    CihazEkleDialog, CihazDuzenleDialog, BakimKaydiDialog, StatsDialog
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UI_DIR   = os.path.join(BASE_DIR, "presentation", "ui")

STATUS_COLORS = {
    'Aktif':   '#10B981',
    'Bakımda': '#F59E0B',
    'Arızalı': '#EF4444',
}


# ─────────────────────────────────────────────────────────────────────────────
class EnvanterWidget(QWidget):
    """
    Envanter yönetim ekranı.

    Bridge sinyallerine abone olur:
        bridge.devices_loaded   → tabloyu günceller
        bridge.operation_failed → hata mesajı gösterir

    Bridge slotlarını çağırır:
        bridge.fetch_devices()  → cihazları yükle
        bridge.delete_device()  → cihaz sil
    """

    def __init__(self, bridge: ServiceBridge, ana_pencere):
        super().__init__()
        uic.loadUi(os.path.join(UI_DIR, "envanter.ui"), self)
        self._bridge     = bridge
        self.ana_pencere = ana_pencere

        # Geri butonu
        btn_geri = QPushButton("⬅  Ana Menüye Dön")
        btn_geri.setObjectName("btn_ana_menu")
        btn_geri.setCursor(Qt.PointingHandCursor)
        btn_geri.setMinimumHeight(40)
        btn_geri.clicked.connect(lambda: self.ana_pencere.stackedWidget.setCurrentIndex(0))
        self.layout().insertWidget(0, btn_geri)

        # Bridge sinyallerine abone ol
        self._bridge.devices_loaded.connect(self._on_devices_loaded)
        self._bridge.operation_failed.connect(self._on_error)

        # UI olayları → köprü slotları
        self.btn_yeni_cihaz.clicked.connect(self._yeni_cihaz_ekle)
        self.btn_duzenle = QPushButton("Cihaz Düzenle")
        self.btn_duzenle.setObjectName("btn_duzenle")
        self.btn_duzenle.setCursor(Qt.PointingHandCursor)
        self.btn_duzenle.clicked.connect(self._cihaz_duzenle)
        # Mevcut butonların yanına ekle (btn_yeni_cihaz'ın yanına)
        self.btn_yeni_cihaz.parent().layout().insertWidget(2, self.btn_duzenle)

        self.btn_sil.clicked.connect(self._cihaz_sil)
        self.btn_bakim.clicked.connect(self._bakim_kaydi_ac)
        
        # Durum butonu artık düzenleme içinde olduğu için gizle
        self.btn_durum.hide()
        self.txt_arama.textChanged.connect(self._arama_yap)

        self.table_cihazlar.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    # ── Slot: Bridge'den gelen veri ──────────────────────────────────────────

    @pyqtSlot(list)
    def _on_devices_loaded(self, devices: list) -> None:
        """devices_loaded sinyalini alır ve tabloyu doldurur."""
        self.table_cihazlar.setRowCount(0)
        for row_idx, device in enumerate(devices):
            self.table_cihazlar.insertRow(row_idx)
            row_data = [
                device.id, device.name, device.serial_number,
                device.category_name, device.status, device.last_maintenance_date
            ]
            for col_idx, value in enumerate(row_data):
                text = str(value) if value is not None else ""
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col_idx == 4:  # Durum sütunu
                    item.setForeground(QColor(STATUS_COLORS.get(text, '#CBD5E1')))
                    font = QFont()
                    font.setBold(True)
                    item.setFont(font)
                self.table_cihazlar.setItem(row_idx, col_idx, item)
            
            # Gizli kategori ID sütunu ekle (eğer yoksa)
            if self.table_cihazlar.columnCount() <= 6:
                self.table_cihazlar.setColumnCount(7)
                self.table_cihazlar.setColumnHidden(6, True)
            
            id_item = QTableWidgetItem(str(device.category_id))
            self.table_cihazlar.setItem(row_idx, 6, id_item)

    @pyqtSlot(str)
    def _on_error(self, message: str) -> None:
        """Hata sinyalini göster."""
        QMessageBox.critical(self, "Hata", message)

    # ── Veri yükleme ─────────────────────────────────────────────────────────

    def verileri_listele(self, arama_metni: str = "") -> None:
        """
        Bridge üzerinden cihaz listesi ister.
        Sonuç _on_devices_loaded slotuna signal olarak gelir.
        """
        self._bridge.fetch_devices(arama_metni)

    def _arama_yap(self) -> None:
        self.verileri_listele(self.txt_arama.text())

    # ── Kullanıcı aksiyonları ─────────────────────────────────────────────────

    def _yeni_cihaz_ekle(self) -> None:
        dialog = CihazEkleDialog(self._bridge)
        if dialog.exec_() == CihazEkleDialog.Accepted:
            # Bridge zaten fetch_devices ve fetch_summary'i tetikliyor
            QMessageBox.information(self, "Başarılı", "Yeni cihaz başarıyla eklendi.")

    def _cihaz_sil(self) -> None:
        rows = self.table_cihazlar.selectionModel().selectedRows()
        if not rows:
            QMessageBox.warning(self, "Uyarı", "Lütfen silmek istediğiniz cihazı tablodan seçin!")
            return
        row      = rows[0].row()
        cihaz_id = int(self.table_cihazlar.item(row, 0).text())
        cihaz_adi = self.table_cihazlar.item(row, 1).text()
        if QMessageBox.question(
            self, "Onay",
            f"'{cihaz_adi}' adlı cihazı (ID: {cihaz_id}) silmek istediğinize emin misiniz?",
            QMessageBox.Yes | QMessageBox.No
        ) == QMessageBox.Yes:
            # Bridge slotu üzerinden silme isteği
            self._bridge.delete_device(cihaz_id, cihaz_adi)
            QMessageBox.information(self, "Başarılı", "Cihaz başarıyla silindi.")

    def _cihaz_duzenle(self) -> None:
        rows = self.table_cihazlar.selectionModel().selectedRows()
        if not rows:
            QMessageBox.warning(self, "Uyarı", "Lütfen düzenlemek istediğiniz cihazı tablodan seçin!")
            return
        
        row = rows[0].row()
        # Tablodan verileri çek
        device_id = int(self.table_cihazlar.item(row, 0).text())
        name      = self.table_cihazlar.item(row, 1).text()
        serial    = self.table_cihazlar.item(row, 2).text()
        status    = self.table_cihazlar.item(row, 4).text()
        
        # Kategori ID'si tablodan gelmiyor olabilir, bu yüzden Device objesine ihtiyacımız olabilir
        # Ama biz tabloya kategori ID'sini 6. sütun olarak eklemiştik (bakalım: _on_devices_loaded)
        category_id = int(self.table_cihazlar.item(row, 6).text()) if self.table_cihazlar.columnCount() > 6 else None

        dialog = CihazDuzenleDialog(self._bridge, device_id, name, serial, category_id, status)
        if dialog.exec_() == CihazDuzenleDialog.Accepted:
            QMessageBox.information(self, "Başarılı", "Cihaz bilgileri güncellendi.")

    def _bakim_kaydi_ac(self) -> None:
        rows = self.table_cihazlar.selectionModel().selectedRows()
        if not rows:
            QMessageBox.warning(self, "Uyarı", "Lütfen cihazı tablodan seçin!")
            return
        row       = rows[0].row()
        cihaz_id  = int(self.table_cihazlar.item(row, 0).text())
        cihaz_adi = self.table_cihazlar.item(row, 1).text()
        dialog = BakimKaydiDialog(self._bridge, cihaz_id, cihaz_adi)
        if dialog.exec_() == BakimKaydiDialog.Accepted:
            QMessageBox.information(self, "Başarılı", "Bakım kaydı oluşturuldu.")


# ─────────────────────────────────────────────────────────────────────────────
class DashboardWidget(QWidget):
    """
    Ana menü dashboard'u — özet stat kartları + navigasyon kartları.

    Bridge üzerinden:
        summary_loaded → stat kartlarını günceller
        stats_loaded   → istatistik dialogunu açar
    """

    def __init__(self, ana_pencere, bridge: ServiceBridge):
        super().__init__()
        self.ana_pencere = ana_pencere
        self._bridge     = bridge
        self._build_ui()

        # Bridge sinyallerine abone ol
        self._bridge.summary_loaded.connect(self._on_summary_loaded)
        self._bridge.operation_failed.connect(self._on_error)

        # İlk yükleme
        self._bridge.fetch_summary()

    # ── UI inşası ────────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        main = QVBoxLayout(self)
        main.setContentsMargins(64, 80, 64, 64) # Üst marjı 36'dan 80'e çıkardık
        main.setSpacing(32) # Boşlukları artırdık

        # Header
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: #FFB6C1;
                border-radius: 8px;
                border: 1px solid #FF69B4;
            }
        """)
        hdr = QVBoxLayout(header)
        hdr.setContentsMargins(32, 20, 32, 20)
        hdr.setSpacing(4)

        lbl_t = QLabel("⚙  Emre Teknik Servis")
        lbl_t.setStyleSheet(
            "color:#4A154B; font-size:36px; font-weight:700; font-family:'SF Pro Display', 'Helvetica Neue', sans-serif; letter-spacing: 1px; background:transparent; border:none;")
        lbl_t.setAlignment(Qt.AlignCenter)

        lbl_s = QLabel("Cihazlarınızı tek ekrandan yönetin ve takip edin")
        lbl_s.setStyleSheet(
            "color:#C71585; font-size:16px; background:transparent; border:none;")
        lbl_s.setAlignment(Qt.AlignCenter)

        hdr.addWidget(lbl_t)
        hdr.addWidget(lbl_s)
        main.addWidget(header)

        # Stat kartları (başlangıçta 0 ile)
        self._stat_labels = {}
        stats_row = QHBoxLayout()
        stats_row.setSpacing(14)
        for key, icon, label, color in [
            ('total',   "📦", "Toplam Cihaz", "#6366F1"),
            ('aktif',   "✅", "Aktif",        "#10B981"),
            ('bakimda', "🔧", "Bakımda",      "#F59E0B"),
            ('arizali', "❌", "Arızalı",      "#EF4444"),
        ]:
            card, val_label = self._stat_card(icon, label, 0, color)
            self._stat_labels[key] = val_label
            stats_row.addWidget(card)
        main.addLayout(stats_row)

        # Navigasyon kartları
        nav_row = QHBoxLayout()
        nav_row.setSpacing(14)
        self.btn_tum_urunler   = self._nav_card("📋", "Envanter",
            "Tüm cihazları listele\narama ve yönetim yap", "#6366F1")
        self.btn_kategoriler   = self._nav_card("🗂", "Kategoriler",
            "Kategoriye göre cihazlara\ngöz at", "#0EA5E9")
        self.btn_istatistikler = self._nav_card("📊", "İstatistikler",
            "Kategori bazlı arıza\nistatistiklerini görüntüle", "#8B5CF6")

        self.btn_tum_urunler.clicked.connect(self._go_to_envanter)
        self.btn_kategoriler.clicked.connect(self._go_to_galeri)
        self.btn_istatistikler.clicked.connect(self._show_stats)

        for btn in (self.btn_tum_urunler, self.btn_kategoriler, self.btn_istatistikler):
            nav_row.addWidget(btn)
        main.addLayout(nav_row)
        main.addStretch()

    def _stat_card(self, icon, label, value, color):
        # We will ignore the color to enforce the monochrome quiet luxury look, or just use it subtly for text.
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border-radius: 8px;
                border: 1px solid #FFB6C1;
            }}
        """)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(4)

        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"color:#FF69B4; font-size:20px; background:transparent; border:none;")
        icon_lbl.setAlignment(Qt.AlignCenter)

        val_lbl = QLabel(str(value))
        val_lbl.setStyleSheet(f"color:#4A154B; font-size:36px; font-weight:700; background:transparent; border:none;")
        val_lbl.setAlignment(Qt.AlignCenter)

        name_lbl = QLabel(label)
        name_lbl.setStyleSheet("color:#94A3B8; font-size:14px; font-weight:500; letter-spacing:0.5px; background:transparent; border:none;")
        name_lbl.setAlignment(Qt.AlignCenter)

        lay.addWidget(icon_lbl)
        lay.addWidget(val_lbl)
        lay.addWidget(name_lbl)

        return card, val_lbl  # val_lbl'yi dışa ver → güncelleme için

    def _nav_card(self, icon, title, desc, color):
        btn = QPushButton()
        btn.setCursor(Qt.PointingHandCursor)
        btn.setMinimumHeight(180)
        
        # İç layout oluştur
        lay = QVBoxLayout(btn)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(12)
        lay.setAlignment(Qt.AlignCenter)

        # Başlık (Büyük)
        lbl_title = QLabel(f"{icon}  {title}")
        lbl_title.setStyleSheet("font-size: 26px; font-weight: 800; color: #4A154B; background: transparent; border: none;")
        lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setAttribute(Qt.WA_TransparentForMouseEvents)

        # Açıklama (Küçük)
        lbl_desc = QLabel(desc)
        lbl_desc.setStyleSheet("font-size: 13px; font-weight: 400; color: #C71585; background: transparent; border: none;")
        lbl_desc.setAlignment(Qt.AlignCenter)
        lbl_desc.setAttribute(Qt.WA_TransparentForMouseEvents)

        lay.addWidget(lbl_title)
        lay.addWidget(lbl_desc)

        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #FFFFFF;
                border: 1px solid #FFB6C1;
                border-radius: 16px;
                color: #C71585;
            }}
            QPushButton:hover {{
                background-color: #FFF0F5;
                border: 1px solid #FF69B4;
                color: #FF1493;
            }}
            QPushButton:pressed {{ background-color: #FFD1DC; border: 1px solid #FF69B4; }}
        """)
        return btn

    # ── Slotlar ──────────────────────────────────────────────────────────────

    @pyqtSlot(dict)
    def _on_summary_loaded(self, summary: dict) -> None:
        """Bridge'den gelen özet verisiyle stat kartlarını günceller."""
        for key, lbl in self._stat_labels.items():
            lbl.setText(str(summary.get(key, 0)))

    @pyqtSlot(str)
    def _on_error(self, message: str) -> None:
        QMessageBox.critical(self, "Hata", message)

    # ── Navigasyon ───────────────────────────────────────────────────────────

    def _go_to_envanter(self) -> None:
        self.ana_pencere.envanter_widget.verileri_listele()
        self.ana_pencere.stackedWidget.setCurrentIndex(1)

    def _go_to_galeri(self) -> None:
        self.ana_pencere.galeri_widget.kategorileri_yukle()
        self.ana_pencere.stackedWidget.setCurrentIndex(2)

    def _show_stats(self) -> None:
        self.progress = QProgressDialog(
            "İstatistikler hazırlanıyor, lütfen bekleyin...", None, 0, 0, self)
        self.progress.setWindowTitle("Raporlanıyor")
        self.progress.setWindowModality(Qt.WindowModal)
        self.progress.setCancelButton(None)
        self.progress.show()

        # Worker servisi doğrudan çağırır (arka plan thread'i)
        # Sonuç bridge yerine doğrudan bu widget'a gelir (thread güvenli)
        self._worker = StatsWorker(self.ana_pencere.service)
        self._worker.finished.connect(self._on_stats_ready)
        self._worker.error.connect(self._on_stats_error)
        self._worker.start()

    @pyqtSlot(list)
    def _on_stats_ready(self, stats: list) -> None:
        if hasattr(self, 'progress') and self.progress:
            self.progress.close()
        StatsDialog(stats, self).exec_()

    @pyqtSlot(str)
    def _on_stats_error(self, message: str) -> None:
        if hasattr(self, 'progress') and self.progress:
            self.progress.close()
        QMessageBox.critical(self, "İstatistik Hatası", message)


# ─────────────────────────────────────────────────────────────────────────────
class KategoriGaleriWidget(QWidget):
    """
    Kategori galeri ekranı.

    Bridge üzerinden:
        categories_loaded → kategori butonlarını oluşturur
        gallery_loaded    → ürün listesini doldurur
    """

    def __init__(self, bridge: ServiceBridge, ana_pencere):
        super().__init__()
        uic.loadUi(os.path.join(UI_DIR, "kategori_galeri.ui"), self)
        self._bridge          = bridge
        self.ana_pencere      = ana_pencere
        self.category_buttons = {}

        # Bridge sinyallerine abone ol
        self._bridge.categories_loaded.connect(self._on_categories_loaded)
        self._bridge.gallery_loaded.connect(self._on_gallery_loaded)

        self.btn_geri.clicked.connect(
            lambda: self.ana_pencere.stackedWidget.setCurrentIndex(0))

    def kategorileri_yukle(self) -> None:
        """Bridge üzerinden kategori listesi ister."""
        self._bridge.fetch_categories()

    @pyqtSlot(list)
    def _on_categories_loaded(self, categories: list) -> None:
        # Mevcut butonları temizle (İlki "Tümü" olduğu için ondan sonrasını temizle)
        for i in reversed(range(1, self.category_layout.count())):
            widget = self.category_layout.itemAt(i).widget()
            if widget is not None:
                widget.deleteLater()

        # Kategori ismine göre ikon haritası
        icon_map = {
            "Masaüstü Bilgisayar": "images/desktop.png",
            "Dizüstü Bilgisayar": "images/laptop.png",
            "Yazıcı": "images/printer.png",
            "Ağ Cihazı": "images/network.png",
            "Klavye": "images/keyboard.png",
            "Mouse": "images/mouse.png",
            "Monitör": "images/monitor.png",
            "Kulaklık": "images/headphone.png"
        }

        # Tüm kategorileri ekle
        for kat in categories:
            kat_id   = kat.id
            kat_isim = kat.name
            
            btn = QToolButton()
            btn.setText(kat_isim)
            btn.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            
            # Kategori ikonunu ekle
            icon_path = os.path.join(BASE_DIR, icon_map.get(kat_isim, "images/default.png"))
            if os.path.exists(icon_path):
                btn.setIcon(QIcon(icon_path))
                btn.setIconSize(QSize(64, 64))
                
            btn.setCursor(Qt.PointingHandCursor)
            btn.setMinimumSize(120, 100)
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            
            # Kat_id'yi closure ile saklayarak bağla
            btn.clicked.connect(lambda checked, kid=kat_id: self._urunleri_goster(kid))
            self.category_layout.addWidget(btn)
            self.category_buttons[kat.id] = btn

        # İlk yükleme — tüm cihazları göster
        self._urunleri_goster(0)

    @pyqtSlot(list)
    def _on_gallery_loaded(self, devices: list) -> None:
        """Bridge'den galeri cihazları geldiğinde listeyi günceller."""
        self.list_urunler.clear()
        self.list_urunler.setIconSize(QSize(128, 128))
        self.list_urunler.setSpacing(10)
        
        category_icon_map = {
            "Masaüstü Bilgisayar": "images/desktop.png",
            "Dizüstü Bilgisayar": "images/laptop.png",
            "Yazıcı": "images/printer.png",
            "Ağ Cihazı": "images/network.png",
            "Klavye": "images/keyboard.png",
            "Mouse": "images/mouse.png",
            "Monitör": "images/monitor.png",
            "Kulaklık": "images/headphone.png"
        }

        for device in devices:
            if device.photo_path:
                foto = device.photo_path
            else:
                foto = category_icon_map.get(device.category_name, "images/default.png")

            item     = QListWidgetItem(device.name)
            tam_yol  = os.path.join(BASE_DIR, foto)
            # Resim yoksa default resim ata
            if not os.path.exists(tam_yol):
                tam_yol = os.path.join(BASE_DIR, "images/default.png")
                
            item.setIcon(QIcon(tam_yol))
            self.list_urunler.addItem(item)

    def _create_category_button(self, name: str, kat_id: int):
        words = name.split()
        lines, current = [], ""
        for word in words:
            candidate = (current + " " + word).strip()
            if len(candidate) > 12 and current:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)

        btn = QPushButton("\n".join(lines))
        btn.setCursor(Qt.PointingHandCursor)
        btn.setMinimumSize(140, 80)
        btn.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #4A154B;
                border: 1px solid #FFB6C1;
                border-radius: 10px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #FFF0F5;
                border: 1px solid #FF69B4;
                color: #FF1493;
            }
        """)
        btn.clicked.connect(lambda checked, kid=kat_id: self._urunleri_goster(kid))
        return btn

    def _urunleri_goster(self, kat_id: int = 0) -> None:
        """Aktif kategori butonunu günceller ve bridge üzerinden galeri yükler."""
        ACTIVE = """QPushButton {
            background-color: #FF69B4; color: #FFFFFF;
            border: 1px solid #FF1493; border-radius: 8px;
            font-size: 13px; font-weight: 500;
        }"""
        INACTIVE = """QPushButton {
            background-color: #FFFFFF; color: #C71585;
            border: 1px solid #FFB6C1; border-radius: 8px;
            font-size: 13px; font-weight: 400;
        }
        QPushButton:hover {
            background-color: #FFF0F5; border: 1px solid #FF69B4; color: #FF1493;
        }"""

        for kid, btn in self.category_buttons.items():
            btn.setStyleSheet(ACTIVE if kid == kat_id else INACTIVE)

        # Signal/Slot üzerinden galeri yükle
        self._bridge.fetch_gallery(kat_id)
