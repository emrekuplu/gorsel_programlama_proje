"""
application/services.py
========================
Onion Architecture — Application Katmanı: HardwareService

Bu katman iş akışlarını (use case) orkestre eder.
Domain modellerini ve SADECE soyut repository arayüzlerini tanır.

❌ Bu modül ASLA:
    - infrastructure.repositories'i doğrudan import ETMEZ
    - sqlite3 kütüphanesine dokunmaz
    - PyQt5 bileşenlerine referans vermez

✅ Bu modül YALNIZCA:
    - domain.models  → Entity'leri kullanır
    - domain.interfaces → Soyut repo sözleşmelerini kullanır
    - İş kurallarını (validation, aggregation) uygular
"""

from typing import List, Optional
from domain.models import (
    Category, Device, MaintenanceRecord, MalfunctionStat,
    DomainValidationError, DuplicateSerialNumberError, GECERLI_DURUMLAR
)
from domain.interfaces import (
    ICategoryRepository, IDeviceRepository, IMaintenanceRepository
)


class HardwareService:
    """
    Donanım Teknik Servis Yönetim Sistemi — Application Service

    Bu sınıf sistemin tüm use case'lerini kapsar:
    - Cihaz kayıt, güncelleme, silme
    - Bakım kaydı oluşturma
    - Kategori ve galeri görünüm sorguları
    - İstatistik üretimi

    Dependency Injection ile kurulan bağımlılıklar somut implementasyona değil,
    soyut arayüzlere (ICategoryRepository vb.) işaret eder.
    """

    # İş kuralı sabitleri
    MAX_AKTIF_CIHAZ = 500  # Sistemin kaldırabileceği maksimum aktif cihaz sayısı

    def __init__(
        self,
        category_repo: ICategoryRepository,
        device_repo: IDeviceRepository,
        maintenance_repo: IMaintenanceRepository
    ):
        # Somut tiplere değil, arayüzlere bağımlıyız (Dependency Inversion Principle)
        self._category_repo = category_repo
        self._device_repo = device_repo
        self._maintenance_repo = maintenance_repo

    # ── Kategori Use Case'leri ────────────────────────────────────────────────

    def get_all_categories(self) -> List[Category]:
        """Sistemdeki tüm kategorileri döndürür."""
        return self._category_repo.get_all()

    # ── Cihaz Use Case'leri ──────────────────────────────────────────────────

    def register_new_device(
        self, name: str, serial_number: str, category_id: Optional[int], status: str
    ) -> int:
        """
        Yeni bir cihazı sisteme kaydeder.

        İş Kuralları (uygulama katmanı sorumluluğu):
        1. Aktif cihaz sayısı MAX_AKTIF_CIHAZ sınırını aşmamalı.
        2. Seri numarası benzersiz olmalı (repo'dan kontrol edilir).
        3. Domain entity kendi validasyonunu yapar (__post_init__).

        Returns:
            Oluşturulan cihazın veritabanı ID'si.

        Raises:
            DomainValidationError: Alan validasyonu başarısız olursa.
            DuplicateSerialNumberError: Seri no zaten kayıtlıysa.
            RuntimeError: Sistem kapasitesi doluysa.
        """
        # İş kuralı #1: Kapasite kontrolü
        aktif_sayisi = self._device_repo.count_by_status('Aktif')
        if aktif_sayisi >= self.MAX_AKTIF_CIHAZ:
            raise RuntimeError(
                f"Sistemde maksimum aktif cihaz sayısına ({self.MAX_AKTIF_CIHAZ}) ulaşıldı."
            )

        # Domain entity oluştur → kendi iş kurallarını uygular
        device = Device(
            id=0,
            name=name,
            serial_number=serial_number,
            category_id=category_id,
            status=status
        )

        # İş kuralı #2: Duplicate seri no → repo kontrol eder
        return self._device_repo.add(device)

    def update_device_status(self, device_id: int, new_status: str) -> None:
        """
        Cihazın operasyonel durumunu günceller.

        İş Kuralı: Durum yalnızca GECERLI_DURUMLAR kümesinden seçilmelidir.
        """
        if new_status not in GECERLI_DURUMLAR:
            raise DomainValidationError(
                f"Geçersiz durum: '{new_status}'. "
                f"Geçerli değerler: {sorted(GECERLI_DURUMLAR)}"
            )
        self._device_repo.update_status(device_id, new_status)

    def update_device(
        self, device_id: int, name: str, serial_number: str, category_id: Optional[int], status: str
    ) -> None:
        """
        Cihaz bilgilerini günceller.
        """
        # Domain entity oluştur → validasyon için
        device = Device(
            id=device_id,
            name=name,
            serial_number=serial_number,
            category_id=category_id,
            status=status
        )
        self._device_repo.update(device)

    def remove_device(self, device_id: int) -> None:
        """
        Cihazı sistemden kaldırır.
        Bağlı bakım kayıtları veritabanı CASCADE kuralıyla otomatik silinir.
        """
        self._device_repo.delete(device_id)

    def search_devices(self, search_text: str = "") -> List[Device]:
        """
        Cihazları arar ve kategori bilgisiyle birlikte listeler.
        search_text boşsa tüm cihazlar döner.
        """
        return self._device_repo.get_all_with_categories(search_text.strip())

    def get_devices_for_gallery(self, category_id: int = 0) -> List[Device]:
        """
        Galeri görünümü için cihazları döndürür.
        category_id == 0 ise tüm kategoriler.
        """
        return self._device_repo.get_gallery_devices(category_id)

    def get_device_summary(self) -> dict:
        """
        Dashboard için özet istatistikleri döndürür.
        Tüm durum sayımları tek bir çağrıda toplanır (N+1 sorgu önlenir).
        """
        devices = self._device_repo.get_all_with_categories()
        return {
            'total': len(devices),
            'aktif': sum(1 for d in devices if d.status == 'Aktif'),
            'bakimda': sum(1 for d in devices if d.status == 'Bakımda'),
            'arizali': sum(1 for d in devices if d.status == 'Arızalı'),
        }

    # ── Bakım Use Case'leri ──────────────────────────────────────────────────

    def record_maintenance(
        self, device_id: int, notes: str, cost: float, date_str: str
    ) -> None:
        """
        Cihaz için bakım kaydı oluşturur.

        İş Kuralı: Bakım notu zorunludur; maliyet negatif olamaz.
        Domain entity bu validasyonları __post_init__'te uygular.
        """
        record = MaintenanceRecord(
            id=0,
            device_id=device_id,
            notes=notes,
            cost=cost,
            date=date_str
        )
        self._maintenance_repo.add(record)

    def get_malfunction_statistics(self) -> List[MalfunctionStat]:
        """
        Kategori bazlı arıza istatistiklerini döndürür.
        Sonuçlar severity_label özelliğiyle zenginleştirilebilir.
        """
        return self._maintenance_repo.get_malfunction_stats()

    def get_maintenance_history(self, device_id: int) -> List[MaintenanceRecord]:
        """Belirli bir cihazın bakım geçmişini döndürür."""
        return self._maintenance_repo.get_history_for_device(device_id)
