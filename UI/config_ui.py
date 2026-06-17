"""
Конфигурация UI - стили и общие настройки
"""

# Основные цвета (по ТЗ из первого проекта)
COLORS = {
    # Основной фон - белый
    'main_bg': '#FFFFFF',
    # Дополнительный фон - #F5DEB3 (пшеничный)
    'extra_bg': '#F5DEB3',
    # Акцент - #DEB887 (тёмный пшеничный)
    'accent': '#DEB887',
    # Фон при скидке >17% - #FFDEAD (бледный пшеничный)
    'discount_high_bg': '#FFDEAD',
    # Цвет для кнопок при наведении
    'accent_dark': '#C9B07A',
    'accent_darker': '#B89B6A',
    
    # Дополнительные цвета
    'success': '#4CAF50',
    'warning': '#FFC107',
    'danger': '#F44336',
    'danger_dark': '#D32F2F',
    'info': '#2196F3',
    'dark': '#333333',
    'white': '#FFFFFF',
    'gray': '#666666',
    'gray_light': '#F0F0F0',
    'light_gray': '#E0E0E0',
    'border': '#CCCCCC',
    'out_of_stock': '#FAFAFA',
    'text_secondary': '#777777'
}

# Основной стиль для приложения
MAIN_STYLE = """
/* Общие настройки */
* {
    font-family: 'Arial', 'Segoe UI', sans-serif;
}

QWidget {
    background-color: #FFFFFF;
    color: #333333;
    font-size: 10pt;
}

/* Главное окно */
QMainWindow {
    background-color: #FFFFFF;
}

/* Вкладки */
QTabWidget::pane {
    background-color: #F5DEB3;
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    top: -1px;
}

QTabBar::tab {
    background-color: #F5DEB3;
    color: #333333;
    padding: 8px 20px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-size: 10pt;
    font-weight: normal;
}

QTabBar::tab:selected {
    background-color: #DEB887;
    color: white;
    font-weight: bold;
}

QTabBar::tab:hover:!selected {
    background-color: #DEB887;
    color: white;
}

/* Кнопки */
QPushButton {
    background-color: #DEB887;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
    font-size: 10pt;
}

QPushButton:hover {
    background-color: #C9B07A;
}

QPushButton:pressed {
    background-color: #B89B6A;
}

QPushButton#dangerBtn {
    background-color: #F44336;
}

QPushButton#dangerBtn:hover {
    background-color: #D32F2F;
}

QPushButton#secondaryBtn {
    background-color: #666666;
}

QPushButton#secondaryBtn:hover {
    background-color: #555555;
}

QPushButton#guestBtn {
    background-color: white;
    color: #DEB887;
    border: 2px solid #DEB887;
}

QPushButton#guestBtn:hover {
    background-color: #F5DEB3;
}

/* Поля ввода */
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    border: 1px solid #E0E0E0;
    border-radius: 6px;
    padding: 8px 12px;
    background-color: white;
    font-size: 10pt;
    selection-background-color: #DEB887;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border-color: #DEB887;
    outline: none;
}

/* Таблицы */
QTableWidget {
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    background-color: white;
    alternate-background-color: #F5DEB3;
    gridline-color: #E0E0E0;
}

QTableWidget::item {
    padding: 8px;
}

QTableWidget::item:selected {
    background-color: #DEB887;
    color: white;
}

QHeaderView::section {
    background-color: #DEB887;
    color: white;
    padding: 10px;
    border: none;
    font-weight: bold;
    font-size: 10pt;
}

/* Списки и комбобоксы */
QComboBox::drop-down {
    border: none;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid #DEB887;
    margin-right: 8px;
}

/* Группы */
QGroupBox {
    border: 1px solid #E0E0E0;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 10px;
    font-weight: bold;
    font-size: 10pt;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 8px;
    background-color: white;
    color: #DEB887;
}

/* Скроллбары */
QScrollBar:vertical {
    border: none;
    background: #F0F0F0;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background: #DEB887;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #C9B07A;
}

QScrollBar:horizontal {
    border: none;
    background: #F0F0F0;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background: #DEB887;
    border-radius: 5px;
    min-width: 30px;
}

/* Меню */
QMenuBar {
    background-color: #F5DEB3;
    border-bottom: 1px solid #E0E0E0;
}

QMenuBar::item {
    padding: 6px 12px;
    background-color: transparent;
}

QMenuBar::item:selected {
    background-color: #DEB887;
    color: white;
}

QMenu {
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 6px;
}

QMenu::item {
    padding: 6px 24px;
}

QMenu::item:selected {
    background-color: #DEB887;
    color: white;
}

/* Сообщения и диалоги */
QMessageBox {
    background-color: white;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* Строка статуса */
QStatusBar {
    background-color: #F5DEB3;
    color: #666666;
    font-size: 9pt;
}

/* Спинбоксы */
QSpinBox::up-button, QDoubleSpinBox::up-button {
    subcontrol-origin: border;
    right: 4px;
}

QSpinBox::down-button, QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    left: -4px;
}

/* Карточки товаров */
ProductCard {
    border: 1px solid #E0E0E0;
    border-radius: 12px;
    background-color: white;
}

ProductCard:hover {
    border-color: #DEB887;
}

/* Label с акцентом */
QLabel[accent="true"] {
    color: #DEB887;
    font-weight: bold;
}

/* Цена */
.price-old {
    text-decoration: line-through;
    color: #F44336;
    font-size: 11pt;
}

.price-new {
    color: #333333;
    font-size: 18pt;
    font-weight: bold;
}

.price-discount {
    background-color: #DEB887;
    color: white;
    border-radius: 12px;
    padding: 4px 10px;
    font-size: 10pt;
    font-weight: bold;
}

/* Категория */
.category-badge {
    background-color: #DEB887;
    color: white;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 9pt;
    font-weight: bold;
}
"""


def get_product_card_style(discount=0, quantity=0):
    """Получить стиль для карточки товара"""
    if quantity == 0:
        return """
            QFrame {
                background-color: #FAFAFA;
                border: 1px solid #E0E0E0;
                border-radius: 12px;
            }
        """
    elif discount > 17:
        return """
            QFrame {
                background-color: #FFDEAD;
                border: 1px solid #E0E0E0;
                border-radius: 12px;
            }
        """
    else:
        return """
            QFrame {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 12px;
            }
            QFrame:hover {
                border-color: #DEB887;
            }
        """


def get_product_row_style(discount=0, quantity=0):
    """Получить стиль для строки товара"""
    if quantity == 0:
        return "background-color: #FAFAFA;"
    elif discount > 17:
        return "background-color: #FFDEAD;"
    return ""