"""
Импорт данных из Excel файлов
Запуск: python import_data.py
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
from config_db import (
    get_connection, init_database, get_categories, get_suppliers,
    get_manufacturers, get_units, get_pickup_points, add_product, add_order
)

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data_xlsx')
PRODUCTS_DIR = os.path.join(os.path.dirname(__file__), 'products')


def import_categories():
    """Импорт категорий"""
    df = pd.read_excel(os.path.join(DATA_DIR, 'Tovar.xlsx'))
    categories = df['Категория товара'].dropna().unique()
    with get_connection() as conn:
        cursor = conn.cursor()
        for cat in categories:
            cursor.execute('INSERT OR IGNORE INTO categories (name) VALUES (?)', (str(cat),))
    print(f"Импортировано категорий: {len(categories)}")


def import_manufacturers():
    """Импорт производителей"""
    df = pd.read_excel(os.path.join(DATA_DIR, 'Tovar.xlsx'))
    manufacturers = df['Производитель'].dropna().unique()
    with get_connection() as conn:
        cursor = conn.cursor()
        for man in manufacturers:
            cursor.execute('INSERT OR IGNORE INTO manufacturers (name) VALUES (?)', (str(man),))
    print(f"Импортировано производителей: {len(manufacturers)}")


def import_suppliers():
    """Импорт поставщиков"""
    df = pd.read_excel(os.path.join(DATA_DIR, 'Tovar.xlsx'))
    suppliers = df['Поставщик'].dropna().unique()
    with get_connection() as conn:
        cursor = conn.cursor()
        for sup in suppliers:
            cursor.execute('INSERT OR IGNORE INTO suppliers (name) VALUES (?)', (str(sup),))
    print(f"Импортировано поставщиков: {len(suppliers)}")


def import_units():
    """Импорт единиц измерения"""
    df = pd.read_excel(os.path.join(DATA_DIR, 'Tovar.xlsx'))
    units = df['Единица измерения'].dropna().unique()
    with get_connection() as conn:
        cursor = conn.cursor()
        for unit in units:
            cursor.execute('INSERT OR IGNORE INTO units (name) VALUES (?)', (str(unit),))
    print(f"Импортировано единиц измерения: {len(units)}")


def import_pickup_points():
    """Импорт пунктов выдачи"""
    df = pd.read_excel(os.path.join(DATA_DIR, 'Пункты выдачи_import.xlsx'), header=None)
    addresses = df[0].dropna().tolist()
    with get_connection() as conn:
        cursor = conn.cursor()
        for addr in addresses:
            cursor.execute('INSERT OR IGNORE INTO pickup_points (address) VALUES (?)', (str(addr),))
    print(f"Импортировано пунктов выдачи: {len(addresses)}")


def import_products():
    """Импорт товаров"""
    df = pd.read_excel(os.path.join(DATA_DIR, 'Tovar.xlsx'))
    
    with get_connection() as conn:
        cursor = conn.cursor()
        count = 0
        
        for idx, row in df.iterrows():
            cursor.execute('SELECT id FROM categories WHERE name = ?', (row['Категория товара'],))
            category_id = cursor.fetchone()[0]
            
            cursor.execute('SELECT id FROM manufacturers WHERE name = ?', (row['Производитель'],))
            manufacturer_id = cursor.fetchone()[0]
            
            cursor.execute('SELECT id FROM suppliers WHERE name = ?', (row['Поставщик'],))
            supplier_id = cursor.fetchone()[0]
            
            cursor.execute('SELECT id FROM units WHERE name = ?', (row['Единица измерения'],))
            unit_id = cursor.fetchone()[0]
            
            # Путь к изображению
            photo_name = row['Фото'] if pd.notna(row['Фото']) else None
            if photo_name:
                image_path = os.path.join(PRODUCTS_DIR, photo_name)
                if not os.path.exists(image_path):
                    image_path = ""
            else:
                image_path = ""
            
            cursor.execute('''
                INSERT OR REPLACE INTO products (
                    article, name, unit_id, price, supplier_id, manufacturer_id,
                    category_id, discount, quantity, description, image_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                row['Артикул'], row['Наименование товара'], unit_id,
                float(row['Цена']), supplier_id, manufacturer_id, category_id,
                float(row['Действующая скидка']) if pd.notna(row['Действующая скидка']) else 0,
                int(row['Кол-во на складе']) if pd.notna(row['Кол-во на складе']) else 0,
                str(row['Описание товара']) if pd.notna(row['Описание товара']) else '',
                image_path
            ))
            count += 1
    
    print(f"Импортировано товаров: {count}")


def import_users():
    """Импорт пользователей"""
    df = pd.read_excel(os.path.join(DATA_DIR, 'user_import.xlsx'))
    with get_connection() as conn:
        cursor = conn.cursor()
        for _, row in df.iterrows():
            cursor.execute('''
                INSERT OR REPLACE INTO users (role, full_name, login, password)
                VALUES (?, ?, ?, ?)
            ''', (row['Роль сотрудника'], row['ФИО'], row['Логин'], row['Пароль']))
    print(f"Импортировано пользователей: {len(df)}")


def import_orders():
    """Импорт заказов"""
    df = pd.read_excel(os.path.join(DATA_DIR, 'Заказ_import.xlsx'))
    
    with get_connection() as conn:
        cursor = conn.cursor()
        
        for _, row in df.iterrows():
            cursor.execute('SELECT id FROM users WHERE full_name = ?', (row['ФИО авторизированного клиента'],))
            user_result = cursor.fetchone()
            user_id = user_result[0] if user_result else 1
            
            cursor.execute('SELECT id FROM pickup_points LIMIT 1')
            pp_result = cursor.fetchone()
            pickup_point_id = pp_result[0] if pp_result else 1
            
            cursor.execute('''
                INSERT OR REPLACE INTO orders (
                    order_number, order_date, delivery_date, pickup_point_id, user_id, status
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                int(row['Номер заказа']), row['Дата заказа'], row['Дата доставки'],
                pickup_point_id, user_id, row['Статус заказа']
            ))
            
            order_id = cursor.lastrowid
            
            items_str = row['Артикул заказа']
            if isinstance(items_str, str):
                parts = items_str.split(',')
                for i in range(0, len(parts), 2):
                    article = parts[i].strip()
                    quantity = int(parts[i + 1].strip()) if i + 1 < len(parts) else 1
                    cursor.execute('SELECT id FROM products WHERE article = ?', (article,))
                    prod_result = cursor.fetchone()
                    if prod_result:
                        cursor.execute('''
                            INSERT OR IGNORE INTO order_items (order_id, product_id, quantity)
                            VALUES (?, ?, ?)
                        ''', (order_id, prod_result[0], quantity))
    
    print(f"Импортировано заказов: {len(df)}")


def import_all():
    """Полный импорт всех данных"""
    print("=" * 50)
    print("Импорт данных в базу данных Мир Игрушек")
    print("=" * 50)
    
    print("\n1. Инициализация структуры БД...")
    init_database()
    
    print("\n2. Импорт справочников...")
    import_categories()
    import_manufacturers()
    import_suppliers()
    import_units()
    import_pickup_points()
    
    print("\n3. Импорт товаров...")
    import_products()
    
    print("\n4. Импорт пользователей...")
    import_users()
    
    print("\n5. Импорт заказов...")
    import_orders()
    
    print("\n" + "=" * 50)
    print("Импорт данных успешно завершен!")
    print("=" * 50)


if __name__ == "__main__":
    import_all()