"""
presentation/workers/stats_worker.py
======================================
Onion Architecture — Presentation Katmanı: Arka Plan İşçisi

Bu modül, istatistik sorgusunu UI thread'ini bloke etmeden çalıştırır.
QThread subclass'ı kullanılarak async bir çalışma modeli kurulmuştur.

Önceden widgets.py içine gömülmüş olan StatsWorker sınıfı buraya taşındı:
    ✅ Separation of Concerns: İşçi mantığı widget'tan ayrıldı
    ✅ Tek Sorumluluk: Bu dosya yalnızca async istatistik çekimini yönetir
    ✅ Yeniden kullanılabilir: Farklı widget'lardan da tetiklenebilir
"""

import time
from PyQt5.QtCore import QThread, pyqtSignal
from application.services import HardwareService


class StatsWorker(QThread):
    """
    İstatistik sorgusunu arka planda çalıştıran QThread işçisi.

    Sinyaller:
        finished (list): Sorgu tamamlandığında istatistik listesiyle tetiklenir.
        error (str): Beklenmedik bir hata oluşursa hata mesajıyla tetiklenir.

    Kullanım:
        worker = StatsWorker(service)
        worker.finished.connect(self.on_stats_ready)
        worker.error.connect(self.on_stats_error)
        worker.start()
    """

    # Tamamlandığında istatistik listesi taşınan sinyal
    finished = pyqtSignal(list)
    # Hata durumunda hata mesajı taşınan sinyal
    error = pyqtSignal(str)

    def __init__(self, service: HardwareService):
        super().__init__()
        self._service = service

    def run(self) -> None:
        """
        Thread gövdesi: Service çağrısı yapılır, sonuç Signal ile yayınlanır.

        NOT: UI thread'i bu metodun içindeki hiçbir şeyi doğrudan görmez;
        iletişim yalnızca `finished` ve `error` sinyalleri üzerinden gerçekleşir.
        """
        try:
            # Gerçekçi bir ağ/disk gecikmesi simülasyonu (demo amaçlı)
            time.sleep(1.2)
            stats = self._service.get_malfunction_statistics()
            self.finished.emit(stats)
        except Exception as exc:
            self.error.emit(
                f"İstatistikler alınırken bir hata oluştu:\n{str(exc)}"
            )
