"""
Форма добавления/редактирования товара
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QTextEdit, QFileDialog, QMessageBox,
    QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap

import os
import shutil
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config_db import (
    get_categories, get_suppliers, get_manufacturers, get_units,
    get_product_by_id, add_product, update_product
)
from UI.config_ui import COLORS

RESOURCES_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'resources')
PRODUCTS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'products')
PICTURE_PLACEHOLDER = os.path.join(RESOURCES_PATH, 'picture.png')

UPLOADED_IMAGES_PATH = os.path.join(PRODUCTS_PATH, 'uploaded')
os.makedirs(UPLOADED_IMAGES_PATH, exist_ok=True)


class ProductForm(QDialog):
    product_saved = pyqtSignal()
    
    def __init__(self, user, product_id=None):
        super().__init__()
        self.user = user
        self.product_id = product_id
        self.image_path = None
        self.old_image_path = None
        
        self.setup_ui()
        self.load_categories()
        self.load_suppliers()
        self.load_manufacturers()
        self.load_units()
        
        if product_id:
            self.setWindowTitle("Редактирование товара")
            self.load_product_data()
        else:
            self.setWindowTitle("Добавление товара")
        
        self.setModal(True)
    
    def setup_ui(self):
        self.setWindowTitle("Мир Игрушек - Товар")
        self.setFixedSize(700, 750)
        self.setStyleSheet(f"background-color: {COLORS['main_bg']};")
        
        icon_path = os.path.join(RESOURCES_PATH, 'icon.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Основная группа
        main_group = QGroupBox("Информация о товаре")
        form_layout = QFormLayout(main_group)
        form_layout.setSpacing(12)
        
        # Артикул
        self.article_input = QLineEdit()
        form_layout.addRow("Артикул:", self.article_input)
        
        # Наименование
        self.name_input = QLineEdit()
        form_layout.addRow("Наименование:", self.name_input)
        
        # Категория
        self.category_combo = QComboBox()
        form_layout.addRow("Категория:", self.category_combo)
        
        # Производитель
        self.manufacturer_combo = QComboBox()
        form_layout.addRow("Производитель:", self.manufacturer_combo)
        
        # Поставщик
        self.supplier_combo = QComboBox()
        form_layout.addRow("Поставщик:", self.supplier_combo)
        
        # Единица измерения
        self.unit_combo = QComboBox()
        form_layout.addRow("Единица измерения:", self.unit_combo)
        
        # Цена
        self.price_input = QDoubleSpinBox()
        self.price_input.setMinimum(0)
        self.price_input.setMaximum(9999999)
        self.price_input.setPrefix("₽ ")
        form_layout.addRow("Цена:", self.price_input)
        
        # Скидка
        self.discount_input = QDoubleSpinBox()
        self.discount_input.setMinimum(0)
        self.discount_input.setMaximum(100)
        self.discount_input.setSuffix("%")
        form_layout.addRow("Скидка:", self.discount_input)
        
        # Количество
        self.quantity_input = QSpinBox()
        self.quantity_input.setMinimum(0)
        self.quantity_input.setMaximum(999999)
        form_layout.addRow("Количество на складе:", self.quantity_input)
        
        # Описание
        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(100)
        form_layout.addRow("Описание:", self.description_input)
        
        layout.addWidget(main_group)
        
        # Фото
        photo_group = QGroupBox("Фотография товара")
        photo_layout = QVBoxLayout(photo_group)
        
        self.photo_label = QLabel()
        self.photo_label.setFixedSize(300, 200)
        self.photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo_label.setStyleSheet(f"border: 1px solid {COLORS['light_gray']}; background-color: white; border-radius: 8px;")
        
        if os.path.exists(PICTURE_PLACEHOLDER):
            pixmap = QPixmap(PICTURE_PLACEHOLDER)
            pixmap = pixmap.scaled(300, 200, Qt.AspectRatioMode.KeepAspectRatio)
            self.photo_label.setPixmap(pixmap)
        
        photo_layout.addWidget(self.photo_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        btn_layout = QHBoxLayout()
        self.select_photo_btn = QPushButton("Выбрать фото")
        self.select_photo_btn.clicked.connect(self.select_photo)
        btn_layout.addWidget(self.select_photo_btn)
        
        self.clear_photo_btn = QPushButton("Очистить фото")
        self.clear_photo_btn.setObjectName("secondaryBtn")
        self.clear_photo_btn.clicked.connect(self.clear_photo)
        btn_layout.addWidget(self.clear_photo_btn)
        
        photo_layout.addLayout(btn_layout)
        layout.addWidget(photo_group)
        
        # Кнопки
        btn_panel = QHBoxLayout()
        btn_panel.addStretch()
        
        self.save_btn = QPushButton("Сохранить")
        self.save_btn.clicked.connect(self.save_product)
        btn_panel.addWidget(self.save_btn)
        
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.setObjectName("secondaryBtn")
        self.cancel_btn.clicked.connect(self.close)
        btn_panel.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_panel)
        
        self.apply_styles()
    
    def load_categories(self):
        categories = get_categories()
        for cat in categories:
            self.category_combo.addItem(cat['name'], cat['id'])
    
    def load_suppliers(self):
        suppliers = get_suppliers()
        for sup in suppliers:
            self.supplier_combo.addItem(sup['name'], sup['id'])
    
    def load_manufacturers(self):
        manufacturers = get_manufacturers()
        for man in manufacturers:
            self.manufacturer_combo.addItem(man['name'], man['id'])
    
    def load_units(self):
        units = get_units()
        for unit in units:
            self.unit_combo.addItem(unit['name'], unit['id'])
    
    def load_product_data(self):
        product = get_product_by_id(self.product_id)
        if product:
            self.article_input.setText(product['article'])
            self.name_input.setText(product['name'])
            self.price_input.setValue(product['price'])
            self.discount_input.setValue(product['discount'])
            self.quantity_input.setValue(product['quantity'])
            self.description_input.setText(product['description'] or "")
            
            idx = self.category_combo.findData(product['category_id'])
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
            
            idx = self.supplier_combo.findData(product['supplier_id'])
            if idx >= 0:
                self.supplier_combo.setCurrentIndex(idx)
            
            idx = self.manufacturer_combo.findData(product['manufacturer_id'])
            if idx >= 0:
                self.manufacturer_combo.setCurrentIndex(idx)
            
            idx = self.unit_combo.findData(product['unit_id'])
            if idx >= 0:
                self.unit_combo.setCurrentIndex(idx)
            
            if product.get('image_path') and os.path.exists(product['image_path']):
                self.old_image_path = product['image_path']
                pixmap = QPixmap(product['image_path'])
                if not pixmap.isNull():
                    pixmap = pixmap.scaled(300, 200, Qt.AspectRatioMode.KeepAspectRatio)
                    self.photo_label.setPixmap(pixmap)
    
    def select_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите фото товара",
            "", "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        
        if file_path:
            ext = os.path.splitext(file_path)[1]
            unique_name = f"uploaded_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
            save_path = os.path.join(UPLOADED_IMAGES_PATH, unique_name)
            
            shutil.copy2(file_path, save_path)
            self.image_path = save_path
            
            pixmap = QPixmap(save_path)
            pixmap = pixmap.scaled(300, 200, Qt.AspectRatioMode.KeepAspectRatio)
            self.photo_label.setPixmap(pixmap)
    
    def clear_photo(self):
        self.image_path = None
        if os.path.exists(PICTURE_PLACEHOLDER):
            pixmap = QPixmap(PICTURE_PLACEHOLDER)
            pixmap = pixmap.scaled(300, 200, Qt.AspectRatioMode.KeepAspectRatio)
            self.photo_label.setPixmap(pixmap)
    
    def save_product(self):
        if not self.article_input.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите артикул товара!")
            return
        
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите наименование товара!")
            return
        
        if self.price_input.value() <= 0:
            QMessageBox.warning(self, "Ошибка", "Цена должна быть больше 0!")
            return
        
        product_data = {
            'article': self.article_input.text().strip(),
            'name': self.name_input.text().strip(),
            'unit_id': self.unit_combo.currentData(),
            'price': self.price_input.value(),
            'supplier_id': self.supplier_combo.currentData(),
            'manufacturer_id': self.manufacturer_combo.currentData(),
            'category_id': self.category_combo.currentData(),
            'discount': self.discount_input.value(),
            'quantity': self.quantity_input.value(),
            'description': self.description_input.toPlainText(),
            'image_path': self.image_path or (self.old_image_path if hasattr(self, 'old_image_path') else "")
        }
        
        try:
            if self.product_id:
                update_product(self.product_id, product_data)
                if self.old_image_path and self.image_path and self.old_image_path != self.image_path:
                    if os.path.exists(self.old_image_path):
                        os.remove(self.old_image_path)
                QMessageBox.information(self, "Успешно", "Товар обновлен!")
            else:
                add_product(product_data)
                QMessageBox.information(self, "Успешно", "Товар добавлен!")
            
            self.product_saved.emit()
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка сохранения: {str(e)}")
    
    def apply_styles(self):
        self.setStyleSheet(f"""
            QGroupBox {{
                border: 1px solid {COLORS['light_gray']};
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 10px;
                font-weight: bold;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }}
            QPushButton {{
                background-color: {COLORS['accent']};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {COLORS['accent_dark']};
            }}
            QPushButton#secondaryBtn {{
                background-color: {COLORS['gray']};
            }}
            QPushButton#secondaryBtn:hover {{
                background-color: #555555;
            }}
            QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
                border: 1px solid {COLORS['light_gray']};
                border-radius: 6px;
                padding: 6px 10px;
                background-color: white;
            }}
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
                border-color: {COLORS['accent']};
            }}
        """)