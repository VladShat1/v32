"""
Окно авторизации
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QIcon, QPixmap

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config_db import get_user_by_login
from UI.config_ui import COLORS

RESOURCES_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'resources')


class LoginWindow(QWidget):
    login_successful = pyqtSignal(dict)
    guest_mode = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Авторизация - Мир Игрушек")
        self.setFixedSize(450, 550)
        self.setStyleSheet(f"background-color: {COLORS['main_bg']};")
        
        icon_path = os.path.join(RESOURCES_PATH, 'icon.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Логотип
        logo_label = QLabel()
        logo_path = os.path.join(RESOURCES_PATH, 'icon.jpg')
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            pixmap = pixmap.scaled(120, 120, Qt.AspectRatioMode.KeepAspectRatio)
            logo_label.setPixmap(pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            logo_label.setText("Мир Игрушек")
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            logo_label.setStyleSheet(f"font-size: 28px; font-weight: bold; color: {COLORS['accent']}; font-family: 'Arial';")
        layout.addWidget(logo_label)
        
        # Заголовок
        title_label = QLabel("Добро пожаловать!")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont("Arial", 16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {COLORS['dark']};")
        layout.addWidget(title_label)
        
        subtitle_label = QLabel("Войдите в свою учетную запись")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet(f"color: {COLORS['gray']}; font-family: 'Arial';")
        layout.addWidget(subtitle_label)
        
        # Разделитель
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet(f"background-color: {COLORS['light_gray']};")
        layout.addWidget(line)
        
        # Поле логина
        login_label = QLabel("Логин (Email)")
        login_label.setStyleSheet("font-weight: bold; color: #333; font-family: 'Arial';")
        layout.addWidget(login_label)
        
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите ваш email")
        self.login_input.setMinimumHeight(40)
        self.login_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                padding: 10px 12px;
                background-color: white;
                font-family: 'Arial';
                font-size: 10pt;
            }
            QLineEdit:focus {
                border-color: #DEB887;
            }
        """)
        layout.addWidget(self.login_input)
        
        # Поле пароля
        password_label = QLabel("Пароль")
        password_label.setStyleSheet("font-weight: bold; color: #333; font-family: 'Arial';")
        layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Введите пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(40)
        self.password_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                padding: 10px 12px;
                background-color: white;
                font-family: 'Arial';
                font-size: 10pt;
            }
            QLineEdit:focus {
                border-color: #DEB887;
            }
        """)
        layout.addWidget(self.password_input)
        
        # Кнопки
        self.login_btn = QPushButton("Войти")
        self.login_btn.setMinimumHeight(45)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #DEB887;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
                font-weight: bold;
                font-family: 'Arial';
                font-size: 11pt;
            }
            QPushButton:hover {
                background-color: #C9B07A;
            }
        """)
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)
        
        self.guest_btn = QPushButton("Продолжить как гость")
        self.guest_btn.setMinimumHeight(40)
        self.guest_btn.setObjectName("guestBtn")
        self.guest_btn.setStyleSheet("""
            QPushButton#guestBtn {
                background-color: white;
                color: #DEB887;
                border: 2px solid #DEB887;
                border-radius: 8px;
                padding: 8px;
                font-weight: bold;
                font-family: 'Arial';
            }
            QPushButton#guestBtn:hover {
                background-color: #F5DEB3;
            }
        """)
        self.guest_btn.clicked.connect(self.handle_guest)
        layout.addWidget(self.guest_btn)
        
        # Enter для входа
        self.login_input.returnPressed.connect(self.handle_login)
        self.password_input.returnPressed.connect(self.handle_login)
        
        self.login_input.setFocus()
    
    def handle_login(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()
        
        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля!")
            return
        
        user = get_user_by_login(login)
        
        if user and user['password'] == password:
            self.login_successful.emit(user)
        else:
            QMessageBox.critical(self, "Ошибка", "Неверный логин или пароль!")
            self.password_input.clear()
            self.password_input.setFocus()
    
    def handle_guest(self):
        reply = QMessageBox.question(self, "Режим гостя", 
            "В этом режиме доступен только просмотр товаров.\nПродолжить?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.guest_mode.emit()