import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'teknik_servis.db')

class DatabaseConnection:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.initialize_database()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def initialize_database(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS kategoriler (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kategori_adi TEXT NOT NULL UNIQUE
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cihazlar (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cihaz_adi TEXT NOT NULL,
                    seri_no TEXT NOT NULL UNIQUE,
                    kategori_id INTEGER,
                    durum TEXT DEFAULT 'Aktif',
                    son_bakim_tarihi TEXT,
                    fotograf_yolu TEXT,
                    FOREIGN KEY (kategori_id) REFERENCES kategoriler (id) ON DELETE SET NULL
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bakim_kayitlari (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cihaz_id INTEGER,
                    islem_notu TEXT,
                    maliyet REAL,
                    tarih TEXT,
                    FOREIGN KEY (cihaz_id) REFERENCES cihazlar (id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS trg_bakim_durum
                AFTER INSERT ON bakim_kayitlari
                BEGIN
                    UPDATE cihazlar SET durum = 'Bakımda' WHERE id = NEW.cihaz_id;
                END;
            ''')
            
            ornek_kategoriler = [
                ('Masaüstü Bilgisayar',), ('Dizüstü Bilgisayar',), 
                ('Yazıcı',), ('Ağ Cihazı',), ('Klavye',), ('Mouse',), 
                ('Monitör',), ('Kulaklık',), ('Diğer Çevre Birimleri',)
            ]
            cursor.executemany('INSERT OR IGNORE INTO kategoriler (kategori_adi) VALUES (?)', ornek_kategoriler)
            conn.commit()
