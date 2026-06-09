"""
presentation/views/main_window.py
===================================
Onion Architecture — Presentation Katmanı: Ana Pencere

AnaPencere, ServiceBridge'i alır ve tüm alt widget'lara iletir.
Widget'lar birbirinden bağımsız olarak bridge'e bağlıdır.

Bağımlılık Kuralı:
    ✅  AnaPencere → ServiceBridge
    ✅  AnaPencere → widget sınıfları (presentation içi)
    ❌  AnaPencere → HardwareService (artık doğrudan değil)
    ❌  AnaPencere → infrastructure.* veya sqlite3
"""

import os
from PyQt5.QtWidgets import QMainWindow
from PyQt5 import uic

from application.services import HardwareService
from presentation.service_bridge import ServiceBridge
from presentation.views.widgets import DashboardWidget, EnvanterWidget, KategoriGaleriWidget

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UI_DIR   = os.path.join(BASE_DIR, "presentation", "ui")


class AnaPencere(QMainWindow):
    """
    Ana uygulama penceresi — Composition Root'tan gelen bağımlılıkları dağıtır.

    Yapım sırası:
        1. HardwareService alınır (dışarıdan inject edilir)
        2. ServiceBridge oluşturulur → service wrap edilir
        3. Her widget bridge ile kurulur
    """

    def __init__(self, service: HardwareService):
        super().__init__()
        uic.loadUi(os.path.join(UI_DIR, "ana_pencere.ui"), self)

        # Service referansını tut (StatsWorker için hâlâ gerekli)
        self.service = service

        # ServiceBridge: UI ↔ Application katmanı Signal/Slot köprüsü
        self.bridge = ServiceBridge(service, parent=self)

        # Widget'ları oluştur ve bridge ile besle
        self.dashboard_widget = DashboardWidget(self, self.bridge)
        self.envanter_widget  = EnvanterWidget(self.bridge, self)
        self.galeri_widget    = KategoriGaleriWidget(self.bridge, self)

        # StackedWidget'a ekle
        self.stackedWidget.addWidget(self.dashboard_widget)  # Index 0
        self.stackedWidget.addWidget(self.envanter_widget)   # Index 1
        self.stackedWidget.addWidget(self.galeri_widget)     # Index 2

        self.stackedWidget.setCurrentIndex(0)
