"""
infrastructure/repositories.py
===============================
Onion Architecture — Infrastructure Katmanı: Repository Implementasyonları

Bu modül domain katmanındaki soyut arayüzleri SQLite üzerinde somutlaştırır.
TÜM SQL sorguları yalnızca bu dosyada yer alır.

Bağımlılık Kuralı:
    Bu modül → domain.interfaces (soyut arayüz)
    Bu modül → domain.models (entity'ler)
    Bu modül → infrastructure.database (bağlantı yöneticisi)

    ❌ Bu modüle presentation veya application katmanı referans VERMEZ.
"""

from typing import List, Optional
from domain.models import Category, Device, MaintenanceRecord, MalfunctionStat, DuplicateSerialNumberError
from domain.interfaces import ICategoryRepository, IDeviceRepository, IMaintenanceRepository
from infrastructure.database import DatabaseConnection


class CategoryRepository(ICategoryRepository):
    """
    Kategori deposunun SQLite implementasyonu.
    ICategoryRepository sözleşmesini yerine getirir.
    """

    def __init__(self, db_conn: DatabaseConnection):
        self._db_conn = db_conn

    def get_all(self) -> List[Category]:
        """Veritabanındaki tüm kategorileri döndürür."""
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, kategori_adi FROM kategoriler ORDER BY kategori_adi")
            return [Category(id=r[0], name=r[1]) for r in cursor.fetchall()]

    def find_by_id(self, category_id: int) -> Optional[Category]:
        """ID'ye göre kategori arar; bulamazsa None döner."""
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, kategori_adi FROM kategoriler WHERE id = ?",
                (category_id,)
            )
            row = cursor.fetchone()
            return Category(id=row[0], name=row[1]) if row else None


class DeviceRepository(IDeviceRepository):
    """
    Cihaz deposunun SQLite implementasyonu.
    IDeviceRepository sözleşmesini yerine getirir.

    Tüm JOIN, LIKE, UPDATE ve DELETE sorguları bu sınıfın metodlarında yaşar.
    """

    def __init__(self, db_conn: DatabaseConnection):
        self._db_conn = db_conn

    def add(self, device: Device) -> int:
        """
        Yeni cihazı veritabanına ekler ve oluşturulan ID'yi döndürür.
        Seri numarası zaten mevcutsa DuplicateSerialNumberError fırlatır.
        """
        if self.exists_by_serial(device.serial_number):
            raise DuplicateSerialNumberError(
                f"'{device.serial_number}' seri numarası zaten kayıtlıdır."
            )
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                '''
                INSERT INTO cihazlar (cihaz_adi, seri_no, kategori_id, durum)
                VALUES (?, ?, ?, ?)
                ''',
                (device.name, device.serial_number, device.category_id, device.status)
            )
            conn.commit()
            return cursor.lastrowid

    def update_status(self, device_id: int, new_status: str) -> None:
        """Cihazın operasyonel durumunu günceller."""
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE cihazlar SET durum = ? WHERE id = ?',
                (new_status, device_id)
            )
            conn.commit()

    def update(self, device: Device) -> None:
        """Cihaz bilgilerini (ad, seri no, kategori vb.) günceller."""
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                '''
                UPDATE cihazlar 
                SET cihaz_adi = ?, seri_no = ?, kategori_id = ?, durum = ?
                WHERE id = ?
                ''',
                (device.name, device.serial_number, device.category_id, device.status, device.id)
            )
            conn.commit()

    def delete(self, device_id: int) -> None:
        """
        Cihazı siler. CASCADE kısıtı sayesinde bağlı bakım kayıtları
        da otomatik olarak temizlenir.
        """
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM cihazlar WHERE id = ?", (device_id,))
            conn.commit()

    def get_all_with_categories(self, search_text: str = "") -> List[Device]:
        """
        Tüm cihazları kategori adıyla birlikte döndürür.
        search_text verilirse cihaz adı ve seri no üzerinde LIKE araması yapar.
        """
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            base_query = '''
                SELECT
                    c.id,
                    c.cihaz_adi,
                    c.seri_no,
                    k.kategori_adi,
                    c.durum,
                    c.son_bakim_tarihi,
                    c.kategori_id
                FROM cihazlar c
                LEFT JOIN kategoriler k ON c.kategori_id = k.id
            '''
            if search_text:
                base_query += " WHERE c.cihaz_adi LIKE ? OR c.seri_no LIKE ?"
                param = f"%{search_text}%"
                cursor.execute(base_query, (param, param))
            else:
                cursor.execute(base_query)

            return [
                Device(
                    id=r[0],
                    name=r[1],
                    serial_number=r[2],
                    category_name=r[3],
                    status=r[4],
                    last_maintenance_date=r[5],
                    category_id=r[6]
                )
                for r in cursor.fetchall()
            ]

    def get_gallery_devices(self, category_id: int = 0) -> List[Device]:
        """
        Galeri görünümü için cihaz listesi döndürür.
        category_id == 0 ise tüm cihazlar; aksi hâlde filtreli.
        """
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            if category_id == 0:
                cursor.execute(
                    "SELECT id, cihaz_adi, seri_no, fotograf_yolu FROM cihazlar ORDER BY cihaz_adi"
                )
            else:
                cursor.execute(
                    "SELECT id, cihaz_adi, seri_no, fotograf_yolu FROM cihazlar "
                    "WHERE kategori_id = ? ORDER BY cihaz_adi",
                    (category_id,)
                )
            return [
                Device(id=r[0], name=r[1], serial_number=r[2], photo_path=r[3])
                for r in cursor.fetchall()
            ]

    def exists_by_serial(self, serial_number: str) -> bool:
        """Verilen seri numarasına ait kayıt var mı kontrol eder."""
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT 1 FROM cihazlar WHERE seri_no = ? LIMIT 1",
                (serial_number,)
            )
            return cursor.fetchone() is not None

    def count_by_status(self, status: str) -> int:
        """Belirtilen durumdaki cihaz sayısını döndürür."""
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM cihazlar WHERE durum = ?",
                (status,)
            )
            row = cursor.fetchone()
            return row[0] if row else 0


class MaintenanceRepository(IMaintenanceRepository):
    """
    Bakım kayıtları deposunun SQLite implementasyonu.
    IMaintenanceRepository sözleşmesini yerine getirir.
    """

    def __init__(self, db_conn: DatabaseConnection):
        self._db_conn = db_conn

    def add(self, record: MaintenanceRecord) -> None:
        """
        Bakım kaydını ekler ve ilgili cihazın son bakım tarihini günceller.
        Durum güncellemesi veritabanı trigger'ı tarafından otomatik yapılır.
        """
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                '''
                INSERT INTO bakim_kayitlari (cihaz_id, islem_notu, maliyet, tarih)
                VALUES (?, ?, ?, ?)
                ''',
                (record.device_id, record.notes, record.cost, record.date)
            )
            # Son bakım tarihini ayrıca güncelle (trigger durum değiştiriyor)
            cursor.execute(
                'UPDATE cihazlar SET son_bakim_tarihi = ? WHERE id = ?',
                (record.date, record.device_id)
            )
            conn.commit()

    def get_malfunction_stats(self) -> List[MalfunctionStat]:
        """
        Kategori bazlı arıza / bakım sayısını azalan sırada döndürür.
        """
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT k.kategori_adi, COUNT(b.id) AS ariza_sayisi
                FROM kategoriler k
                JOIN cihazlar c ON k.id = c.kategori_id
                JOIN bakim_kayitlari b ON c.id = b.cihaz_id
                GROUP BY k.id
                ORDER BY ariza_sayisi DESC
            ''')
            return [
                MalfunctionStat(category_name=r[0], malfunction_count=r[1])
                for r in cursor.fetchall()
            ]

    def get_history_for_device(self, device_id: int) -> List[MaintenanceRecord]:
        """Belirli bir cihaza ait tüm bakım kayıtlarını tarih sırasına göre döndürür."""
        with self._db_conn.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                '''
                SELECT id, cihaz_id, islem_notu, maliyet, tarih
                FROM bakim_kayitlari
                WHERE cihaz_id = ?
                ORDER BY tarih DESC
                ''',
                (device_id,)
            )
            return [
                MaintenanceRecord(
                    id=r[0], device_id=r[1], notes=r[2], cost=r[3], date=r[4]
                )
                for r in cursor.fetchall()
            ]
