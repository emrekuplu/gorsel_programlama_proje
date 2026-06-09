"""
presentation/service_bridge.py
================================
Onion Architecture — Presentation / Application Köprüsü

Bu modül, UI bileşenleri ile Application katmanı (HardwareService) arasındaki
iletişimi PyQt5 Signal/Slot mekanizması üzerinden kurar.

── Neden bu katman gerekli? ──────────────────────────────────────────────────

Doğrudan çağrı (tightly coupled):
    widget → service.search_devices()   ← UI thread'i bloke, sıkı bağımlı

Signal/Slot köprüsü (loosely coupled):
    widget → bridge.request_devices.emit(...)
          ← bridge.devices_loaded.emit(result) ← widget güncellenir

Bu yaklaşımın avantajları:
    ✅ UI bileşeni iş mantığından tamamen soyutlanır
    ✅ Birden fazla widget aynı sinyale abone olabilir
    ✅ Mock bridge ile UI testi kolaylaşır
    ✅ Hoca'nın istediği "Signal/Slot üzerinden iletişim" karşılanır

── Mimari not ────────────────────────────────────────────────────────────────

ServiceBridge, Presentation katmanında yaşar ve YALNIZCA:
    - application.services.HardwareService  →  bağımlı olduğu tek dış birim
    - PyQt5.QtCore.pyqtSignal               →  haberleşme mekanizması

Infrastructure veya sqlite3 hakkında hiçbir bilgisi yoktur.
"""

from typing import List, Optional
from PyQt5.QtCore import QObject, pyqtSignal, pyqtSlot

from application.services import HardwareService
from domain.models import Device, Category, MalfunctionStat


class ServiceBridge(QObject):
    """
    UI ↔ Application katmanı Signal/Slot köprüsü.

    ── Giden Sinyaller (Service → UI) ───────────────────────────────────────
    devices_loaded      : Cihaz listesi hazır → EnvanterWidget'a gider
    categories_loaded   : Kategori listesi hazır → Combo box / galeri butonları
    gallery_loaded      : Galeri cihazları hazır → KategoriGaleriWidget'a gider
    stats_loaded        : İstatistikler hazır → DashboardWidget'a gider
    summary_loaded      : Dashboard özet sayıları hazır
    operation_success   : İşlem başarılıysa mesaj taşır (ekleme, silme vb.)
    operation_failed    : İşlem başarısızsa hata mesajı taşır

    ── Alınan Slotlar (UI → Service) ────────────────────────────────────────
    fetch_devices       : Cihazları yükle (search_text ile)
    fetch_categories    : Kategorileri yükle
    fetch_gallery       : Galeri cihazlarını yükle (category_id ile)
    fetch_stats         : İstatistikleri yükle
    fetch_summary       : Dashboard özetini yükle
    add_device          : Yeni cihaz ekle
    delete_device       : Cihaz sil
    update_status       : Cihaz durumunu güncelle
    add_maintenance     : Bakım kaydı ekle
    """

    # ── Giden Sinyaller ───────────────────────────────────────────────────────
    devices_loaded    = pyqtSignal(list)   # List[Device]
    categories_loaded = pyqtSignal(list)   # List[Category]
    gallery_loaded    = pyqtSignal(list)   # List[Device]
    stats_loaded      = pyqtSignal(list)   # List[MalfunctionStat]
    summary_loaded    = pyqtSignal(dict)   # {'total': int, 'aktif': int, ...}

    operation_success = pyqtSignal(str)    # Başarı mesajı
    operation_failed  = pyqtSignal(str)    # Hata mesajı

    def __init__(self, service: HardwareService, parent: QObject = None):
        super().__init__(parent)
        self._service = service

    # ── Sorgulama Slotları ────────────────────────────────────────────────────

    @pyqtSlot(str)
    def fetch_devices(self, search_text: str = "") -> None:
        """
        Cihaz listesini yükler ve devices_loaded sinyaliyle UI'ya iletir.
        Hata oluşursa operation_failed sinyali tetiklenir.
        """
        try:
            devices = self._service.search_devices(search_text)
            self.devices_loaded.emit(devices)
        except Exception as exc:
            self.operation_failed.emit(f"Cihazlar yüklenemedi:\n{exc}")

    @pyqtSlot()
    def fetch_categories(self) -> None:
        """Kategori listesini yükler ve categories_loaded sinyaliyle bildirir."""
        try:
            categories = self._service.get_all_categories()
            self.categories_loaded.emit(categories)
        except Exception as exc:
            self.operation_failed.emit(f"Kategoriler yüklenemedi:\n{exc}")

    @pyqtSlot(int)
    def fetch_gallery(self, category_id: int = 0) -> None:
        """Galeri cihazlarını yükler ve gallery_loaded sinyaliyle bildirir."""
        try:
            devices = self._service.get_devices_for_gallery(category_id)
            self.gallery_loaded.emit(devices)
        except Exception as exc:
            self.operation_failed.emit(f"Galeri yüklenemedi:\n{exc}")

    @pyqtSlot()
    def fetch_summary(self) -> None:
        """Dashboard özet sayılarını yükler ve summary_loaded sinyaliyle bildirir."""
        try:
            summary = self._service.get_device_summary()
            self.summary_loaded.emit(summary)
        except Exception as exc:
            self.operation_failed.emit(f"Özet bilgisi alınamadı:\n{exc}")

    @pyqtSlot()
    def fetch_stats(self) -> None:
        """Arıza istatistiklerini yükler ve stats_loaded sinyaliyle bildirir."""
        try:
            stats = self._service.get_malfunction_statistics()
            self.stats_loaded.emit(stats)
        except Exception as exc:
            self.operation_failed.emit(f"İstatistikler alınamadı:\n{exc}")

    # ── Komut Slotları ────────────────────────────────────────────────────────

    @pyqtSlot(str, str, int, str)
    def add_device(self, name: str, serial_number: str, category_id: Optional[int], status: str) -> None:
        """
        Yeni cihazı kaydeder.
        Başarıda operation_success, hata durumunda operation_failed tetiklenir.
        Başarıdan sonra devices_loaded ve summary_loaded güncellenir.
        """
        try:
            self._service.register_new_device(name, serial_number, category_id, status)
            self.operation_success.emit(f"'{name}' cihazı başarıyla eklendi.")
            # UI'yı güncel tutmak için otomatik yenileme
            self.fetch_devices()
            self.fetch_summary()
        except Exception as exc:
            self.operation_failed.emit(f"Cihaz eklenirken hata oluştu:\n{exc}")

    @pyqtSlot(int, str, str, int, str)
    def update_device(self, device_id: int, name: str, serial_number: str, category_id: Optional[int], status: str) -> None:
        """
        Cihaz bilgilerini günceller.
        """
        try:
            self._service.update_device(device_id, name, serial_number, category_id, status)
            self.operation_success.emit(f"'{name}' cihazı başarıyla güncellendi.")
            self.fetch_devices()
            self.fetch_summary()
        except Exception as exc:
            self.operation_failed.emit(f"Cihaz güncellenirken hata oluştu:\n{exc}")

    @pyqtSlot(int, str)
    def delete_device(self, device_id: int, device_name: str = "") -> None:
        """
        Cihazı siler.
        Başarıda operation_success, hata durumunda operation_failed tetiklenir.
        """
        try:
            self._service.remove_device(device_id)
            name_part = f"'{device_name}' adlı c" if device_name else "C"
            self.operation_success.emit(f"{name_part}ihaz (ID: {device_id}) başarıyla silindi.")
            self.fetch_devices()
            self.fetch_summary()
        except Exception as exc:
            self.operation_failed.emit(f"Silme işlemi başarısız:\n{exc}")

    @pyqtSlot(int, str)
    def update_status(self, device_id: int, new_status: str) -> None:
        """
        Cihaz durumunu günceller.
        """
        try:
            self._service.update_device_status(device_id, new_status)
            self.operation_success.emit(
                f"Cihaz (ID: {device_id}) durumu '{new_status}' olarak güncellendi."
            )
            self.fetch_devices()
            self.fetch_summary()
        except Exception as exc:
            self.operation_failed.emit(f"Durum güncellenemedi:\n{exc}")

    @pyqtSlot(int, str, float, str)
    def add_maintenance(self, device_id: int, notes: str, cost: float, date_str: str) -> None:
        """
        Bakım kaydı oluşturur.
        Başarıda cihaz listesi ve özet otomatik yenilenir.
        """
        try:
            self._service.record_maintenance(device_id, notes, cost, date_str)
            self.operation_success.emit("Bakım kaydı başarıyla oluşturuldu.")
            self.fetch_devices()
            self.fetch_summary()
        except Exception as exc:
            self.operation_failed.emit(f"Bakım kaydı oluşturulamadı:\n{exc}")
