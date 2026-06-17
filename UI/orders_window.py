"""
Окно просмотра заказов (с карточками)
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QGridLayout, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QIcon, QFont

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config_db import get_all_orders, get_order_items, delete_order
from UI.config_ui import COLORS

RESOURCES_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'resources')


class OrderCard(QFrame):
    """Карточка заказа"""
    
    def __init__(self, order, user, parent=None):
        super().__init__(parent)
        self.order = order
        self.user = user
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка карточки заказа"""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        status_color = COLORS['info'] if self.order['status'] == 'Новый' else COLORS['success']
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 1px solid {COLORS['light_gray']};
                border-radius: 12px;
            }}
            QFrame:hover {{
                border-color: {COLORS['accent']};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 15, 20, 15)
        
        # Верхняя строка: номер заказа и статус
        top_layout = QHBoxLayout()
        
        number_label = QLabel(f"Заказ №{self.order['order_number']}")
        number_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #333;")
        top_layout.addWidget(number_label)
        
        top_layout.addStretch()
        
        status_label = QLabel(self.order['status'])
        status_label.setStyleSheet(f"""
            background-color: {status_color};
            color: white;
            border-radius: 15px;
            padding: 4px 12px;
            font-size: 12px;
            font-weight: bold;
        """)
        top_layout.addWidget(status_label)
        
        layout.addLayout(top_layout)
        
        # Дата заказа
        date_label = QLabel(f"Дата заказа: {self.order['order_date']}")
        date_label.setStyleSheet("color: #666; font-size: 13px;")
        layout.addWidget(date_label)
        
        # Дата доставки
        delivery_text = self.order['delivery_date'] if self.order['delivery_date'] else "Не указана"
        delivery_label = QLabel(f"Дата выдачи: {delivery_text}")
        delivery_label.setStyleSheet("color: #666; font-size: 13px;")
        layout.addWidget(delivery_label)
        
        # Адрес пункта выдачи
        address_label = QLabel(f"{self.order.get('pickup_address', 'Адрес не указан')}")
        address_label.setWordWrap(True)
        address_label.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(address_label)
        
        # Клиент
        client_label = QLabel(f"{self.order.get('user_name', 'Клиент не указан')}")
        client_label.setStyleSheet("color: #888; font-size: 12px;")
        layout.addWidget(client_label)
        
        # Кнопка просмотра
        view_btn = QPushButton("Подробнее")
        view_btn.clicked.connect(self.show_details)
        layout.addWidget(view_btn)
        
        # Кнопка удаления для админа
        if self.user and self.user.get('role') == 'Администратор':
            delete_btn = QPushButton("Удалить заказ")
            delete_btn.setObjectName("dangerBtn")
            delete_btn.clicked.connect(self.delete_order)
            layout.addWidget(delete_btn)
    
    def show_details(self):
        """Показать детали заказа"""
        items = get_order_items(self.order['id'])
        
        items_text = "\n".join([f"  • {item['name']} x {item['quantity']} шт. — {item['price']:.2f} ₽" for item in items])
        
        total_sum = sum(item['price'] * item['quantity'] * (1 - item.get('discount', 0)/100) for item in items)
        
        QMessageBox.information(self, f"Заказ №{self.order['order_number']}",
            f"ЗАКАЗ №{self.order['order_number']}\n"
            f"{'='*40}\n"
            f"Дата заказа: {self.order['order_date']}\n"
            f"Дата выдачи: {self.order.get('delivery_date', 'Не указана')}\n"
            f"Пункт выдачи: {self.order.get('pickup_address', 'Не указан')}\n"
            f"Клиент: {self.order.get('user_name', 'Не указан')}\n"
            f"Статус: {self.order['status']}\n"
            f"{'='*40}\n"
            f"Товары в заказе:\n{items_text}\n"
            f"{'='*40}\n"
            f"Итого: {total_sum:.2f} ₽")
    
    def delete_order(self):
        """Удаление заказа"""
        reply = QMessageBox.question(self, "Удаление заказа",
            f"Вы уверены, что хотите удалить заказ №{self.order['order_number']}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                delete_order(self.order['id'])
                QMessageBox.information(self, "Успешно", "Заказ удален!")
                parent = self.window()
                if hasattr(parent, 'load_orders'):
                    parent.load_orders()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка удаления: {str(e)}")


class OrdersWindow(QWidget):
    """Окно просмотра заказов"""
    
    back_requested = pyqtSignal()
    
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.orders = []
        
        self.setup_ui()
        self.load_orders()
    
    def setup_ui(self):
        self.setWindowTitle(f"Мир Игрушек - Заказы ({self.user.get('role', 'Пользователь')})")
        self.setMinimumSize(900, 600)
        self.setStyleSheet(f"background-color: {COLORS['main_bg']};")
        
        icon_path = os.path.join(RESOURCES_PATH, 'icon.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Верхняя панель
        top_panel = QHBoxLayout()
        
        logo_label = QLabel("МИР ИГРУШЕК")
        logo_label.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {COLORS['accent']};")
        top_panel.addWidget(logo_label)
        
        top_panel.addStretch()
        
        user_label = QLabel(f"{self.user.get('full_name', self.user.get('login', ''))}")
        user_label.setStyleSheet(f"color: {COLORS['gray']}; font-size: 12px;")
        top_panel.addWidget(user_label)
        
        back_btn = QPushButton("◀ Назад к товарам")
        back_btn.setMinimumHeight(35)
        back_btn.clicked.connect(self.back_requested)
        top_panel.addWidget(back_btn)
        
        layout.addLayout(top_panel)
        
        # Заголовок
        title_label = QLabel("ИСТОРИЯ ЗАКАЗОВ")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #333; margin: 20px;")
        layout.addWidget(title_label)
        
        # Область с карточками заказов
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: #F0F0F0;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #DEB887;
                border-radius: 5px;
                min-height: 20px;
            }
        """)
        
        self.cards_container = QWidget()
        self.cards_layout = QGridLayout(self.cards_container)
        self.cards_layout.setSpacing(20)
        self.cards_layout.setContentsMargins(10, 10, 10, 10)
        
        self.scroll_area.setWidget(self.cards_container)
        layout.addWidget(self.scroll_area)
        
        # Статусная строка
        self.status_label = QLabel("")
        self.status_label.setStyleSheet(f"color: {COLORS['gray']}; font-size: 11px; padding: 5px;")
        layout.addWidget(self.status_label)
    
    def load_orders(self):
        """Загрузка заказов"""
        self.orders = get_all_orders()
        self.update_cards()
        self.status_label.setText(f"Всего заказов: {len(self.orders)}")
    
    def update_cards(self):
        """Обновление карточек заказов"""
        for i in reversed(range(self.cards_layout.count())):
            widget = self.cards_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        row = 0
        col = 0
        max_cols = 2
        
        for order in self.orders:
            card = OrderCard(order, self.user)
            self.cards_layout.addWidget(card, row, col)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1