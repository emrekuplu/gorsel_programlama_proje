"""
domain/interfaces.py
====================
Onion Architecture — Domain Katmanı Soyut Arayüzleri

Bu modül, Repository Pattern'in soyut tarafını tanımlar.
Infrastructure katmanı bu arayüzleri implement eder;
Application katmanı ise sadece bu arayüzleri bilir.

Bağımlılık Kuralı:
    Infrastructure → Domain (implements)
    Application    → Domain (depends on)
    Presentation   → Application (depends on)
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from domain.models import Category, Device, MaintenanceRecord, MalfunctionStat


class ICategoryRepository(ABC):
    """
    Kategori veri erişim sözleşmesi.
    Tüm implementasyonlar (SQLite, PostgreSQL, In-Memory vb.) bu arayüzü uygulamalıdır.
    """

    @abstractmethod
    def get_all(self) -> List[Category]:
        """Sistemdeki tüm kategorileri döndürür."""
        ...

    @abstractmethod
    def find_by_id(self, category_id: int) -> Optional[Category]:
        """Verilen ID'ye sahip kategoriyi döndürür; bulunamazsa None."""
        ...


class IDeviceRepository(ABC):
    """
    Cihaz veri erişim sözleşmesi.
    SQL sorguları bu arayüzün dışında görünmez; implementasyon detayıdır.
    """

    @abstractmethod
    def add(self, device: Device) -> int:
        """
        Yeni bir cihaz kaydeder ve atanan ID'yi döndürür.
        Duplicate seri no durumunda ValueError fırlatır.
        """
        ...

    @abstractmethod
    def update_status(self, device_id: int, new_status: str) -> None:
        """Cihazın operasyonel durumunu günceller."""
        ...

    @abstractmethod
    def update(self, device: Device) -> None:
        """Cihaz bilgilerini (ad, seri no, kategori vb.) günceller."""
        ...

    @abstractmethod
    def delete(self, device_id: int) -> None:
        """Cihazı ve bağlı kayıtlarını sistemden siler."""
        ...

    @abstractmethod
    def get_all_with_categories(self, search_text: str = "") -> List[Device]:
        """
        Tüm cihazları kategori adıyla birlikte listeler.
        search_text verilirse cihaz adı veya seri no üzerinde LIKE filtresi uygular.
        """
        ...

    @abstractmethod
    def get_gallery_devices(self, category_id: int = 0) -> List[Device]:
        """
        Galeri görünümü için cihazları döndürür.
        category_id == 0 ise tüm cihazlar; aksi hâlde ilgili kategoriye filtreler.
        """
        ...

    @abstractmethod
    def exists_by_serial(self, serial_number: str) -> bool:
        """Verilen seri numarasına sahip bir cihaz varsa True döner."""
        ...

    @abstractmethod
    def count_by_status(self, status: str) -> int:
        """Belirtilen durumdaki cihaz sayısını döndürür."""
        ...


class IMaintenanceRepository(ABC):
    """
    Bakım kayıtları veri erişim sözleşmesi.
    """

    @abstractmethod
    def add(self, record: MaintenanceRecord) -> None:
        """Yeni bakım kaydı oluşturur ve ilgili cihaz bakım tarihini günceller."""
        ...

    @abstractmethod
    def get_malfunction_stats(self) -> List[MalfunctionStat]:
        """Kategori bazlı arıza / bakım istatistiklerini döndürür."""
        ...

    @abstractmethod
    def get_history_for_device(self, device_id: int) -> List[MaintenanceRecord]:
        """Belirli bir cihaza ait tüm bakım geçmişini döndürür."""
        ...
