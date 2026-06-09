"""
presentation/views/dialogs.py
===============================
Onion Architecture — Presentation Katmanı: Dialog Pencereleri

Bu modüldeki dialog'lar artık HardwareService'i doğrudan çağırmak yerine
ServiceBridge üzerinden iletişim kuruyor.

Bağımlılık Kuralı:
    ✅  dialog → ServiceBridge (presentation katmanı içi bağımlılık — uygun)
    ✅  dialog → domain.models (salt okuma, tipler için — uygun)
    ❌  dialog → infrastructure.* veya sqlite3  (ASLA)
"""

import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QDialog, QMessageBox, QVBoxLayout, QLabel, QHBoxLayout, QFrame
)
from PyQt5 import uic
from PyQt5.QtCore import pyqtSlot

from presentation.service_bridge import ServiceBridge

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UI_DIR   = os.path.join(BASE_DIR, "presentation", "ui")


class CihazEkleDialog(QDialog):
    """
    Yeni cihaz ekleme dialog'u.

    ServiceBridge üzerinden çalışır:
        bridge.add_device.emit(...)  → bridge.operation_success/failed → dialog tepki verir
    """

    def __init__(self, bridge: ServiceBridge):
        super().__init__()
        uic.loadUi(os.path.join(UI_DIR, "cihaz_ekle.ui"), self)
        self._bridge = bridge
        self._kayit_basarili = False

        # Kategorileri yükle: Bridge'den kategori sinyali bekliyoruz
        self._bridge.categories_loaded.connect(self._on_categories_loaded)
        self._bridge.operation_success.connect(self._on_success)
        self._bridge.operation_failed.connect(self._on_failed)

        self._bridge.fetch_categories()

        self.btn_kaydet.clicked.connect(self._kaydet)
        self.btn_iptal.clicked.connect(self.reject)

    @pyqtSlot(list)
    def _on_categories_loaded(self, categories: list) -> None:
        """Kategoriler yüklendiğinde ComboBox'ı doldurur."""
        self.cmb_kategori.clear()
        for kat in categories:
            self.cmb_kategori.addItem(kat.name, kat.id)
        # Bağlantıyı tek seferlik kullan; tekrar tetiklenmemesi için kes
        try:
            self._bridge.categories_loaded.disconnect(self._on_categories_loaded)
        except TypeError:
            pass

    @pyqtSlot(str)
    def _on_success(self, message: str) -> None:
        """İşlem başarılı olduğunda dialog'u kapat."""
        self._kayit_basarili = True
        # Bağlantıları temizle
        try:
            self._bridge.operation_success.disconnect(self._on_success)
            self._bridge.operation_failed.disconnect(self._on_failed)
        except TypeError:
            pass
        self.accept()

    @pyqtSlot(str)
    def _on_failed(self, message: str) -> None:
        """İşlem başarısız olduğunda hata göster."""
        QMessageBox.critical(self, "Hata", message)

    def reject(self) -> None:
        """Dialog iptal edildiğinde bağlantıları temizle."""
        try:
            self._bridge.categories_loaded.disconnect(self._on_categories_loaded)
            self._bridge.operation_success.disconnect(self._on_success)
            self._bridge.operation_failed.disconnect(self._on_failed)
        except TypeError:
            pass
        super().reject()

    def _kaydet(self) -> None:
        """Formu doğrular ve bridge üzerinden kaydet sinyalini gönderir."""
        ad       = self.txt_cihaz_adi.text().strip()
        seri_no  = self.txt_seri_no.text().strip()
        kat_id   = self.cmb_kategori.currentData()
        durum    = self.cmb_durum.currentText()

        if not ad or not seri_no:
            QMessageBox.warning(self, "Uyarı", "Lütfen Cihaz Adı ve Seri No alanlarını doldurun.")
            return

        # Bridge slotu üzerinden: UI asla servis metodunu doğrudan çağırmıyor
        # @pyqtSlot dekoratörlü metod, sinyal gibi değil doğrudan çağrılır
        self._bridge.add_device(ad, seri_no, kat_id if kat_id else None, durum)


class CihazDuzenleDialog(QDialog):
    """
    Mevcut cihazı düzenleme dialog'u.
    CihazEkleDialog ile aynı UI'yı kullanır.
    """

    def __init__(self, bridge: ServiceBridge, device_id, name, serial, category_id, status):
        super().__init__()
        uic.loadUi(os.path.join(UI_DIR, "cihaz_ekle.ui"), self)
        self._bridge = bridge
        self._device_id = device_id

        # Başlığı ve buton metnini değiştir
        self.setWindowTitle("Cihaz Düzenle")
        self.btn_kaydet.setText("Güncelle")

        # Mevcut verileri doldur
        self.txt_cihaz_adi.setText(name)
        self.txt_seri_no.setText(serial)
        self.cmb_durum.setCurrentText(status)

        self._bridge.categories_loaded.connect(self._on_categories_loaded)
        self._bridge.operation_success.connect(self._on_success)
        self._bridge.operation_failed.connect(self._on_failed)

        self._initial_category_id = category_id
        self._bridge.fetch_categories()

        self.btn_kaydet.clicked.connect(self._guncelle)
        self.btn_iptal.clicked.connect(self.reject)

    @pyqtSlot(list)
    def _on_categories_loaded(self, categories: list) -> None:
        self.cmb_kategori.clear()
        selected_idx = 0
        for idx, kat in enumerate(categories):
            self.cmb_kategori.addItem(kat.name, kat.id)
            if kat.id == self._initial_category_id:
                selected_idx = idx
        self.cmb_kategori.setCurrentIndex(selected_idx)
        try:
            self._bridge.categories_loaded.disconnect(self._on_categories_loaded)
        except TypeError:
            pass

    @pyqtSlot(str)
    def _on_success(self, message: str) -> None:
        try:
            self._bridge.operation_success.disconnect(self._on_success)
            self._bridge.operation_failed.disconnect(self._on_failed)
        except TypeError:
            pass
        self.accept()

    @pyqtSlot(str)
    def _on_failed(self, message: str) -> None:
        QMessageBox.critical(self, "Hata", message)

    def _guncelle(self) -> None:
        ad       = self.txt_cihaz_adi.text().strip()
        seri_no  = self.txt_seri_no.text().strip()
        kat_id   = self.cmb_kategori.currentData()
        durum    = self.cmb_durum.currentText()

        if not ad or not seri_no:
            QMessageBox.warning(self, "Uyarı", "Lütfen Cihaz Adı ve Seri No alanlarını doldurun.")
            return

        self._bridge.update_device(self._device_id, ad, seri_no, kat_id if kat_id else None, durum)





class BakimKaydiDialog(QDialog):
    """
    Bakım kaydı oluşturma dialog'u.
    Bridge'in add_maintenance slotunu kullanır.
    """

    def __init__(self, bridge: ServiceBridge, cihaz_id: int, cihaz_adi: str):
        super().__init__()
        uic.loadUi(os.path.join(UI_DIR, "bakim_kaydi.ui"), self)
        self._bridge   = bridge
        self._cihaz_id = cihaz_id

        self.lbl_cihaz_adi.setText(f"{cihaz_adi} (ID: {cihaz_id})")

        self._bridge.operation_success.connect(self._on_success)
        self._bridge.operation_failed.connect(self._on_failed)

        self.btn_kaydet.clicked.connect(self._kaydet)
        self.btn_iptal.clicked.connect(self.reject)

    @pyqtSlot(str)
    def _on_success(self, message: str) -> None:
        try:
            self._bridge.operation_success.disconnect(self._on_success)
            self._bridge.operation_failed.disconnect(self._on_failed)
        except TypeError:
            pass
        self.accept()

    @pyqtSlot(str)
    def _on_failed(self, message: str) -> None:
        QMessageBox.critical(self, "Hata", message)

    def _kaydet(self) -> None:
        islem_notu  = self.txt_islem_notu.toPlainText().strip()
        maliyet_str = self.txt_maliyet.text().strip()

        if not islem_notu:
            QMessageBox.warning(self, "Uyarı", "Lütfen işlem notunu giriniz.")
            return

        try:
            maliyet = float(maliyet_str) if maliyet_str else 0.0
        except ValueError:
            QMessageBox.warning(self, "Uyarı", "Lütfen geçerli bir maliyet tutarı giriniz (Örn: 1500.50).")
            return

        tarih = datetime.now().strftime('%Y-%m-%d')

        # Bridge slotu üzerinden: tarih, not, maliyet bridge metoduna gönderiliyor
        self._bridge.add_maintenance(self._cihaz_id, islem_notu, maliyet, tarih)


class StatsDialog(QDialog):
    """
    Kategori bazlı arıza istatistikleri dialog'u.
    Bu dialog salt okunur veri gösterir; bridge sinyali gerekmez.
    """

    def __init__(self, stats: list, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Kategori Arıza İstatistikleri")
        self.setMinimumWidth(520)
        self._build_ui(stats)

    def _build_ui(self, stats: list) -> None:
        layout = QVBoxLayout(self)

        title = QLabel("📊  En Çok Arıza Çıkaran Kategoriler")
        title.setStyleSheet(
            "font-size: 18px; font-weight: bold; margin-bottom: 12px; color: #4A154B;"
        )
        layout.addWidget(title)

        if not stats:
            layout.addWidget(QLabel("Henüz arıza/bakım kaydı bulunmamaktadır."))
            return

        max_ariza = max(s.malfunction_count for s in stats) or 1

        for index, stat in enumerate(stats):
            row = QHBoxLayout()

            # Önem etiketi — domain modelin severity_label özelliği kullanılıyor
            severity = stat.severity_label
            severity_color = {
                "Kritik": "#EF4444",
                "Yüksek": "#F59E0B",
                "Orta":   "#FF69B4",
                "Düşük":  "#10B981",
            }.get(severity, "#4A154B")

            lbl_kat = QLabel(f"{stat.category_name}")
            lbl_kat.setMinimumWidth(160)
            lbl_kat.setStyleSheet("color: #333333; font-weight: 600;")

            lbl_count = QLabel(f"{stat.malfunction_count}")
            lbl_count.setMinimumWidth(30)
            lbl_count.setStyleSheet(f"color: {severity_color}; font-weight: 700;")

            bar = QFrame()
            bar.setFixedHeight(22)
            bar.setStyleSheet(
                f"background-color: {severity_color}; border-radius: 4px;"
            )
            width = int((stat.malfunction_count / max_ariza) * 240)
            bar.setFixedWidth(max(10, width))

            lbl_severity = QLabel(f"[{severity}]")
            lbl_severity.setStyleSheet(f"color: {severity_color}; font-size: 11px; font-weight: 700;")

            row.addWidget(lbl_kat)
            row.addWidget(lbl_count)
            row.addWidget(bar)
            row.addWidget(lbl_severity)
            row.addStretch()
            layout.addLayout(row)
