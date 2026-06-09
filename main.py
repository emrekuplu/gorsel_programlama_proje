

import sys
from PyQt5.QtWidgets import QApplication

# ── Infrastructure bileşenleri ────────────────────────────────────────────────
from infrastructure.database import DatabaseConnection
from infrastructure.repositories import CategoryRepository, DeviceRepository, MaintenanceRepository

# ── Application katmanı ───────────────────────────────────────────────────────
from application.services import HardwareService

# ── Presentation katmanı ──────────────────────────────────────────────────────
from presentation.views.main_window import AnaPencere
from presentation.styles.dark_theme import DARK_THEME   # ← artık doğru katmanda


def main():
   

    # ── Adım 1: Infrastructure ───────────────────────────────────────────────
    db_conn          = DatabaseConnection()
    category_repo    = CategoryRepository(db_conn)    # ICategoryRepository impl.
    device_repo      = DeviceRepository(db_conn)      # IDeviceRepository impl.
    maintenance_repo = MaintenanceRepository(db_conn)  # IMaintenanceRepository impl.

    # ── Adım 2: Application ──────────────────────────────────────────────────
    # HardwareService somut repo sınıflarını değil, arayüzleri parametre olarak alıyor
    hardware_service = HardwareService(category_repo, device_repo, maintenance_repo)

    # ── Adım 3: Presentation ─────────────────────────────────────────────────
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_THEME)

    # AnaPencere içinde ServiceBridge otomatik oluşturulur
    pencere = AnaPencere(hardware_service)
    pencere.show()

    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
