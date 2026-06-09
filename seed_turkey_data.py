import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'teknik_servis.db')

def seed():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Kategori ID'lerini al
    cursor.execute("SELECT id, kategori_adi FROM kategoriler")
    kategoriler = {row[1]: row[0] for row in cursor.fetchall()}

    # Türkiye'de yaygın cihazlar
    cihazlar = [
        ('Monster Tulpar T7 V20.5', 'MON-TUL-001', kategoriler.get('Dizüstü Bilgisayar'), 'Aktif'),
        ('Monster Abra A5 V17.2', 'MON-ABR-002', kategoriler.get('Dizüstü Bilgisayar'), 'Aktif'),
        ('Casper Excalibur G770', 'CAS-EXC-001', kategoriler.get('Dizüstü Bilgisayar'), 'Aktif'),
        ('Casper Nirvana C350', 'CAS-NIR-001', kategoriler.get('Dizüstü Bilgisayar'), 'Aktif'),
        ('Vestel V-UHD 43" Monitör', 'VES-MON-001', kategoriler.get('Monitör'), 'Aktif'),
        ('Samsung Odyssey G5', 'SAM-ODY-001', kategoriler.get('Monitör'), 'Bakımda'),
        ('Logitech G102 Lightsync', 'LOG-G102-001', kategoriler.get('Mouse'), 'Aktif'),
        ('SteelSeries Arctis 7', 'STE-ARC-001', kategoriler.get('Kulaklık'), 'Aktif'),
        ('Razer BlackWidow V3', 'RAZ-BLW-001', kategoriler.get('Klavye'), 'Aktif'),
        ('Xiaomi Mi WiFi Extender', 'XIA-WIF-001', kategoriler.get('Ağ Cihazı'), 'Aktif'),
        ('Huawei MateBook D16', 'HUA-MAT-001', kategoriler.get('Dizüstü Bilgisayar'), 'Aktif'),
        ('Zyxel VMG3625-T50B', 'ZYX-VDS-001', kategoriler.get('Ağ Cihazı'), 'Aktif'),
        ('Beko 24" Ofis Monitörü', 'BEK-MON-001', kategoriler.get('Monitör'), 'Arızalı'),
        ('Everest KM-R77 Set', 'EVE-KMR-001', kategoriler.get('Klavye'), 'Aktif'),
    ]

    for cihaz in cihazlar:
        try:
            cursor.execute('''
                INSERT INTO cihazlar (cihaz_adi, seri_no, kategori_id, durum)
                VALUES (?, ?, ?, ?)
            ''', cihaz)
            print(f"Eklendi: {cihaz[0]}")
        except sqlite3.IntegrityError:
            print(f"Atlandı (Zaten var): {cihaz[0]}")

    conn.commit()

    # Bazı bakım kayıtları ekle
    cursor.execute("SELECT id FROM cihazlar WHERE seri_no = 'SAM-ODY-001'")
    samsung_id = cursor.fetchone()
    if samsung_id:
        cursor.execute('''
            INSERT INTO bakim_kayitlari (cihaz_id, islem_notu, maliyet, tarih)
            VALUES (?, ?, ?, ?)
        ''', (samsung_id[0], 'Panel değişimi yapıldı.', 1250.0, '2024-05-01'))

    cursor.execute("SELECT id FROM cihazlar WHERE seri_no = 'MON-TUL-001'")
    monster_id = cursor.fetchone()
    if monster_id:
        cursor.execute('''
            INSERT INTO bakim_kayitlari (cihaz_id, islem_notu, maliyet, tarih)
            VALUES (?, ?, ?, ?)
        ''', (monster_id[0], 'Termal macun yenileme ve fan temizliği.', 450.0, '2024-04-15'))

    conn.commit()
    conn.close()
    print("Veri ekleme tamamlandı.")

if __name__ == "__main__":
    seed()
