import sys
import os
from PyQt6.QtWidgets import QApplication, QMessageBox, QSplashScreen
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QFont

# Импорт стилей
from UI.config_ui import MAIN_STYLE, COLORS

# Импорт окон
from UI.login_window import LoginWindow
from UI.products_window import ProductsWindow
from UI.orders_window import OrdersWindow


class MainApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        
        # Применяем глобальный стиль
        self.app.setStyleSheet(MAIN_STYLE)
        
        # Устанавливаем шрифт по умолчанию
        font = QFont("Arial", 10)
        self.app.setFont(font)
        
        self.start_login()
    
    def start_login(self):
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.start_main_app)
        self.login_window.guest_mode.connect(self.start_guest_mode)
        self.login_window.show()
    
    def start_main_app(self, user):
        self.login_window.close()
        self.main_window = ProductsWindow(user)
        self.main_window.logout_requested.connect(self.back_to_login)
        self.main_window.orders_requested.connect(self.show_orders)
        self.main_window.show()
    
    def start_guest_mode(self):
        self.login_window.close()
        guest_user = {'id': -1, 'role': 'Гость', 'full_name': 'Гость', 'login': 'guest'}
        self.main_window = ProductsWindow(guest_user)
        self.main_window.logout_requested.connect(self.back_to_login)
        self.main_window.show()
    
    def show_orders(self):
        if hasattr(self, 'main_window'):
            user = self.main_window.user
            self.orders_window = OrdersWindow(user)
            self.orders_window.back_requested.connect(self.back_to_products)
            self.orders_window.show()
            self.main_window.hide()
    
    def back_to_products(self):
        if hasattr(self, 'orders_window'):
            self.orders_window.close()
        if hasattr(self, 'main_window'):
            self.main_window.show()
    
    def back_to_login(self):
        if hasattr(self, 'main_window'):
            self.main_window.close()
        self.start_login()
    
    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    # Проверяем наличие БД
    if not os.path.exists("mir_igrushek.db"):
        QMessageBox.warning(None, "Внимание", 
            "База данных не найдена!\n\nЗапустите сначала:\n"
            "1. python init_db.py\n"
            "2. python import_data.py")
    else:
        app = MainApp()
        app.run()