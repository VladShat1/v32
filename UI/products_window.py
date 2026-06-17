"""
Окно просмотра товаров
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QScrollArea, QFrame, QGridLayout,
    QMessageBox, QDialog, QFormLayout, QSpinBox, QDialogButtonBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QIcon, QPixmap

import os
import sys
from datetime import datetime

# Добавляем путь к родительской папке
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config_db import (
    get_all_products, search_products, get_products_sorted,
    get_suppliers, delete_product, get_pickup_points, add_order
)
from UI.config_ui import COLORS, MAIN_STYLE

RESOURCES_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'resources')
PRODUCTS_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'products')
PICTURE_PLACEHOLDER = os.path.join(RESOURCES_PATH, 'picture.png')


class ProductCard(QFrame):
    """Карточка товара"""
    
    edit_clicked = pyqtSignal(int)
    order_clicked = pyqtSignal(dict)
    
    def __init__(self, product, user, parent=None):
        super().__init__(parent)
        self.product = product
        self.user = user
        self.setup_ui()
    
    def setup_ui(self):
        """Настройка карточки товара"""
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setMinimumHeight(200)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Цвет фона по ТЗ
        if self.product.get('quantity', 0) == 0:
            bg_color = COLORS['out_of_stock']
        elif self.product.get('discount', 0) > 17:
            bg_color = COLORS['discount_high_bg']
        else:
            bg_color = COLORS['main_bg']
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 1px solid {COLORS['light_gray']};
                border-radius: 12px;
            }}
            QFrame:hover {{
                border-color: {COLORS['accent']};
            }}
        """)
        
        layout = QHBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Левая часть - фото
        self.image_label = QLabel()
        self.image_label.setFixedSize(150, 150)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet(f"background-color: {COLORS['extra_bg']}; border-radius: 10px;")
        
        pixmap = self.load_image()
        if not pixmap.isNull():
            pixmap = pixmap.scaled(140, 140, Qt.AspectRatioMode.KeepAspectRatio)
            self.image_label.setPixmap(pixmap)
        
        layout.addWidget(self.image_label)
        
        # Правая часть - информация
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        
        # Название и категория
        title_layout = QHBoxLayout()
        
        category_label = QLabel(self.product.get('category_name', 'Нет категории'))
        category_label.setStyleSheet(f"""
            background-color: {COLORS['accent']};
            color: white;
            font-size: 10px;
            font-weight: bold;
            padding: 4px 12px;
            border-radius: 12px;
        """)
        title_layout.addWidget(category_label)
        
        name_label = QLabel(self.product.get('name', 'Без названия'))
        name_label.setWordWrap(True)
        name_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #333;")
        title_layout.addWidget(name_label, 1)
        
        right_layout.addLayout(title_layout)
        
        # Производитель и поставщик
        info_layout = QHBoxLayout()
        
        man_label = QLabel(f"Производитель: {self.product.get('manufacturer_name', 'Не указан')}")
        man_label.setStyleSheet("color: #666; font-size: 10px;")
        info_layout.addWidget(man_label)
        
        sup_label = QLabel(f"Поставщик: {self.product.get('supplier_name', 'Не указан')}")
        sup_label.setStyleSheet("color: #666; font-size: 10px;")
        info_layout.addWidget(sup_label)
        
        info_layout.addStretch()
        right_layout.addLayout(info_layout)
        
        # Разделитель
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet(f"background-color: {COLORS['light_gray']}; max-height: 1px;")
        right_layout.addWidget(line)
        
        # Цена
        price = self.product.get('price', 0)
        discount = self.product.get('discount', 0)
        
        price_layout = QHBoxLayout()
        
        if discount > 0:
            final_price = price * (1 - discount / 100)
            
            old_price_label = QLabel(f"{price:.2f} ₽")
            old_price_label.setStyleSheet("text-decoration: line-through; color: red; font-size: 12px;")
            price_layout.addWidget(old_price_label)
            
            new_price_label = QLabel(f"{final_price:.2f} ₽")
            new_price_label.setStyleSheet("color: black; font-size: 18px; font-weight: bold;")
            price_layout.addWidget(new_price_label)
            
            discount_label = QLabel(f"-{discount:.0f}%")
            discount_label.setStyleSheet(f"""
                background-color: {COLORS['accent']};
                color: white;
                border-radius: 12px;
                padding: 4px 10px;
                font-size: 10px;
                font-weight: bold;
            """)
            price_layout.addWidget(discount_label)
        else:
            price_label = QLabel(f"{price:.2f} ₽")
            price_label.setStyleSheet("color: black; font-size: 18px; font-weight: bold;")
            price_layout.addWidget(price_label)
        
        price_layout.addStretch()
        right_layout.addLayout(price_layout)
        
        # Количество на складе
        quantity = self.product.get('quantity', 0)
        if quantity == 0:
            stock_label = QLabel("Нет в наличии")
            stock_label.setStyleSheet("color: red; font-size: 12px; font-weight: bold;")
        else:
            stock_label = QLabel(f"В наличии: {quantity} шт.")
            stock_label.setStyleSheet("color: #333; font-size: 12px;")
        right_layout.addWidget(stock_label)
        
        # Кнопки действий
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        if self.user and self.user.get('role') == 'Авторизированный клиент' and quantity > 0:
            order_btn = QPushButton("Заказать")
            order_btn.setFixedSize(100, 32)
            order_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {COLORS['success']};
                }}
            """)
            order_btn.clicked.connect(lambda: self.order_clicked.emit(self.product))
            btn_layout.addWidget(order_btn)
        
        if self.user and self.user.get('role') == 'Администратор':
            edit_btn = QPushButton("Редактировать")
            edit_btn.setFixedSize(100, 32)
            edit_btn.clicked.connect(lambda: self.edit_clicked.emit(self.product['id']))
            btn_layout.addWidget(edit_btn)
            
            delete_btn = QPushButton("Удалить")
            delete_btn.setFixedSize(80, 32)
            delete_btn.setObjectName("dangerBtn")
            delete_btn.clicked.connect(self.delete_product)
            btn_layout.addWidget(delete_btn)
        
        btn_layout.addStretch()
        right_layout.addLayout(btn_layout)
        
        layout.addLayout(right_layout, 1)
    
    def load_image(self):
        """Загрузка фото"""
        photo_path = self.product.get('image_path', '')
        pixmap = QPixmap()
        
        if photo_path and os.path.exists(photo_path):
            pixmap = QPixmap(photo_path)
        
        if pixmap.isNull():
            if os.path.exists(PICTURE_PLACEHOLDER):
                pixmap = QPixmap(PICTURE_PLACEHOLDER)
        
        return pixmap
    
    def delete_product(self):
        """Удаление товара"""
        reply = QMessageBox.question(
            self, "Удаление товара",
            f"Удалить товар?\n{self.product.get('name', '')}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if delete_product(self.product['id']):
                QMessageBox.information(self, "Успешно", "Товар удален!")
                parent = self.window()
                if hasattr(parent, 'load_products'):
                    parent.load_products()
            else:
                QMessageBox.warning(self, "Ошибка", "Товар в заказах, удалить нельзя!")


class ProductsWindow(QWidget):
    """Окно просмотра товаров"""
    
    logout_requested = pyqtSignal()
    orders_requested = pyqtSignal()
    
    def __init__(self, user=None):
        super().__init__()
        self.user = user
        self.products = []
        self.current_supplier_filter = None
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.timeout.connect(self.perform_search)
        
        self.setup_ui()
        self.load_products()
    
    def setup_ui(self):
        role_text = "Гость" if not self.user else self.user.get('role', 'Пользователь')
        self.setWindowTitle(f"Мир Игрушек - Товары ({role_text})")
        self.setMinimumSize(1200, 700)
        
        icon_path = os.path.join(RESOURCES_PATH, 'icon.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        self.setStyleSheet(MAIN_STYLE)
        
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Верхняя панель
        top_panel = QHBoxLayout()
        
        logo_label = QLabel("МИР ИГРУШЕК")
        logo_label.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {COLORS['accent']};")
        top_panel.addWidget(logo_label)
        
        top_panel.addStretch()
        
        if self.user:
            user_label = QLabel(f"{self.user.get('full_name', self.user.get('login', ''))}")
            user_label.setStyleSheet(f"color: {COLORS['gray']}; font-size: 12px;")
            top_panel.addWidget(user_label)
        
        logout_btn = QPushButton("Выход")
        logout_btn.setMaximumWidth(100)
        logout_btn.setObjectName("secondaryBtn")
        logout_btn.clicked.connect(self.logout_requested)
        top_panel.addWidget(logout_btn)
        
        if self.user and self.user.get('role') in ['Менеджер', 'Администратор']:
            orders_btn = QPushButton("Заказы")
            orders_btn.setMaximumWidth(100)
            orders_btn.clicked.connect(self.orders_requested)
            top_panel.addWidget(orders_btn)
        
        main_layout.addLayout(top_panel)
        
        # Панель поиска
        filter_panel = QHBoxLayout()
        filter_panel.setSpacing(10)
        
        filter_panel.addWidget(QLabel("Поиск:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по названию...")
        self.search_input.setMinimumHeight(35)
        self.search_input.textChanged.connect(self.on_search_text_changed)
        filter_panel.addWidget(self.search_input, 2)
        
        # Фильтр по поставщику
        filter_panel.addWidget(QLabel("Поставщик:"))
        self.supplier_filter = QComboBox()
        self.supplier_filter.setMinimumHeight(35)
        self.supplier_filter.addItem("Все поставщики", None)
        for sup in get_suppliers():
            self.supplier_filter.addItem(sup['name'], sup['id'])
        self.supplier_filter.currentIndexChanged.connect(self.on_filter_changed)
        filter_panel.addWidget(self.supplier_filter)
        
        # Сортировка
        filter_panel.addWidget(QLabel("Сортировка:"))
        self.sort_combo = QComboBox()
        self.sort_combo.setMinimumHeight(35)
        self.sort_combo.addItem("По умолчанию", None)
        self.sort_combo.addItem("Цена ↑", "price_asc")
        self.sort_combo.addItem("Цена ↓", "price_desc")
        self.sort_combo.addItem("Кол-во ↑", "quantity_asc")
        self.sort_combo.addItem("Кол-во ↓", "quantity_desc")
        self.sort_combo.currentIndexChanged.connect(self.on_sort_changed)
        filter_panel.addWidget(self.sort_combo)
        
        main_layout.addLayout(filter_panel)
        
        # Область с карточками
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        
        self.cards_container = QWidget()
        self.cards_layout = QGridLayout(self.cards_container)
        self.cards_layout.setSpacing(20)
        self.cards_layout.setContentsMargins(10, 10, 10, 10)
        
        self.scroll_area.setWidget(self.cards_container)
        main_layout.addWidget(self.scroll_area)
        
        # Кнопка добавления товара (для админа)
        if self.user and self.user.get('role') == 'Администратор':
            add_btn = QPushButton("+ Добавить товар")
            add_btn.setMinimumHeight(40)
            add_btn.setMinimumWidth(150)
            add_btn.clicked.connect(self.add_product)
            main_layout.addWidget(add_btn, alignment=Qt.AlignmentFlag.AlignRight)
        
        # Статус
        self.status_label = QLabel("")
        self.status_label.setStyleSheet(f"color: {COLORS['gray']}; font-size: 11px; padding: 5px;")
        main_layout.addWidget(self.status_label)
    
    def load_products(self):
        self.products = get_all_products()
        self.update_cards()
        self.status_label.setText(f"Всего товаров: {len(self.products)}")
    
    def update_cards(self):
        # Очищаем
        for i in reversed(range(self.cards_layout.count())):
            widget = self.cards_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        # Добавляем карточки
        row = 0
        col = 0
        max_cols = 2
        
        for product in self.products:
            card = ProductCard(product, self.user)
            card.edit_clicked.connect(self.edit_product)
            card.order_clicked.connect(self.create_order)
            self.cards_layout.addWidget(card, row, col)
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
    
    def create_order(self, product):
        """Оформление заказа"""
        pickup_points = get_pickup_points()
        if not pickup_points:
            QMessageBox.warning(self, "Ошибка", "Нет доступных пунктов выдачи!")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Оформление заказа")
        dialog.setMinimumWidth(400)
        dialog.setStyleSheet(MAIN_STYLE)
        
        layout = QFormLayout(dialog)
        
        layout.addRow("Товар:", QLabel(product.get('name', '')))
        layout.addRow("Цена:", QLabel(f"{product.get('price', 0):.2f} ₽"))
        
        quantity_spin = QSpinBox()
        quantity_spin.setMinimum(1)
        quantity_spin.setMaximum(product.get('quantity', 0))
        quantity_spin.setValue(1)
        layout.addRow("Количество:", quantity_spin)
        
        point_combo = QComboBox()
        for point in pickup_points:
            point_combo.addItem(point['address'], point['id'])
        layout.addRow("Пункт выдачи:", point_combo)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            quantity = quantity_spin.value()
            point_id = point_combo.currentData()
            
            order_number = int(datetime.now().timestamp())
            
            order_data = {
                'order_number': order_number,
                'order_date': datetime.now().strftime("%Y-%m-%d"),
                'delivery_date': None,
                'pickup_point_id': point_id,
                'user_id': self.user['id'],
                'pickup_code': str(order_number)[-6:],
                'status': 'Новый'
            }
            
            items = [{
                'product_id': product['id'],
                'quantity': quantity
            }]
            
            try:
                add_order(order_data, items)
                QMessageBox.information(self, "Успешно", 
                    f"Заказ №{order_number} оформлен!\nКод получения: {str(order_number)[-6:]}")
                self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка: {str(e)}")
    
    def edit_product(self, product_id):
        from UI.product_form import ProductForm
        self.product_form = ProductForm(self.user, product_id)
        self.product_form.product_saved.connect(self.load_products)
        self.product_form.show()
    
    def add_product(self):
        from UI.product_form import ProductForm
        self.product_form = ProductForm(self.user)
        self.product_form.product_saved.connect(self.load_products)
        self.product_form.show()
    
    def on_search_text_changed(self, text):
        self.search_timer.start(300)
    
    def perform_search(self):
        search_text = self.search_input.text().strip()
        if search_text:
            self.products = search_products(search_text, self.current_supplier_filter)
        else:
            self.products = get_all_products()
            if self.current_supplier_filter:
                self.products = [p for p in self.products if p.get('supplier_id') == self.current_supplier_filter]
        self.update_cards()
        self.status_label.setText(f"Найдено: {len(self.products)}")
    
    def on_filter_changed(self):
        self.current_supplier_filter = self.supplier_filter.currentData()
        self.perform_search()
    
    def on_sort_changed(self):
        sort_value = self.sort_combo.currentData()
        if sort_value == "price_asc":
            self.products = get_products_sorted('price', True)
        elif sort_value == "price_desc":
            self.products = get_products_sorted('price', False)
        elif sort_value == "quantity_asc":
            self.products = get_products_sorted('quantity', True)
        elif sort_value == "quantity_desc":
            self.products = get_products_sorted('quantity', False)
        else:
            self.products = get_all_products()
        self.update_cards()