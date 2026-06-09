"""
domain/models.py
================
Onion Architecture — Domain Entity ve Value Object Tanımları

Bu modül projenin en içteki halkasıdır.
Hiçbir dış katmana (infrastructure, UI, application) bağımlılığı yoktur.
Domain nesneleri kendi iş kurallarını kendileri uygular.
"""

from dataclasses import dataclass, field
from typing import Optional

# ── Geçerli cihaz durumları (Value Set) ──────────────────────────────────────
GECERLI_DURUMLAR = frozenset({'Aktif', 'Bakımda', 'Arızalı'})


# ── Domain Exceptions ────────────────────────────────────────────────────────
class DomainValidationError(ValueError):
    """Domain iş kuralı ihlali durumunda fırlatılır."""
    pass


class DuplicateSerialNumberError(DomainValidationError):
    """Aynı seri numarasıyla ikinci bir cihaz oluşturulurken fırlatılır."""
    pass


# ── Entities ─────────────────────────────────────────────────────────────────
@dataclass
class Category:
    """
    Kategori Entity'si.
    Cihazları sınıflandırmak için kullanılır (Masaüstü, Yazıcı, Ağ Cihazı vb.)
    """
    id: int
    name: str

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise DomainValidationError("Kategori adı boş olamaz.")


@dataclass
class Device:
    """
    Cihaz Entity'si — temel domain nesnesi.

    İş Kuralları:
    - Cihaz adı ve seri numarası zorunludur.
    - Durum yalnızca tanımlı değerlerden birini alabilir.
    - Seri numarası en az 3 karakter olmalıdır.
    """
    id: int
    name: str
    serial_number: str
    category_id: Optional[int] = None
    category_name: Optional[str] = None
    status: str = 'Aktif'
    last_maintenance_date: Optional[str] = None
    photo_path: Optional[str] = None

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise DomainValidationError("Cihaz adı boş olamaz.")
        if not self.serial_number or len(self.serial_number.strip()) < 3:
            raise DomainValidationError("Seri numarası en az 3 karakter olmalıdır.")
        if self.status not in GECERLI_DURUMLAR:
            raise DomainValidationError(
                f"Geçersiz durum: '{self.status}'. "
                f"Geçerli değerler: {sorted(GECERLI_DURUMLAR)}"
            )

    def is_operational(self) -> bool:
        """Cihaz operasyonel (Aktif) durumdaysa True döner."""
        return self.status == 'Aktif'

    def needs_attention(self) -> bool:
        """Cihaz Bakımda veya Arızalı ise True döner."""
        return self.status in ('Bakımda', 'Arızalı')


@dataclass
class MaintenanceRecord:
    """
    Bakım Kaydı Entity'si.

    İş Kuralları:
    - İşlem notu (notes) zorunludur.
    - Maliyet negatif olamaz.
    - Tarih YYYY-MM-DD formatında olmalıdır.
    """
    id: int
    device_id: int
    notes: str
    cost: float
    date: str

    def __post_init__(self):
        if not self.notes or not self.notes.strip():
            raise DomainValidationError("Bakım notu boş olamaz.")
        if self.cost < 0:
            raise DomainValidationError("Bakım maliyeti negatif olamaz.")
        if len(self.date) != 10 or self.date[4] != '-' or self.date[7] != '-':
            raise DomainValidationError(
                f"Tarih formatı geçersiz: '{self.date}'. Beklenen: YYYY-MM-DD"
            )


@dataclass
class MalfunctionStat:
    """
    Kategori bazlı arıza istatistiği (Read Model / Projection).
    Bu nesne domain entity değil, raporlama amaçlı bir veri taşıyıcısıdır.
    """
    category_name: str
    malfunction_count: int

    @property
    def severity_label(self) -> str:
        """Arıza sayısına göre önem etiketini döndürür."""
        if self.malfunction_count >= 10:
            return "Kritik"
        elif self.malfunction_count >= 5:
            return "Yüksek"
        elif self.malfunction_count >= 2:
            return "Orta"
        return "Düşük"
