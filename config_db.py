"""
Конфигурация базы данных
"""

import sqlite3
import os
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "MirIgrushek.db")


@contextmanager
def get_connection():
    """Контекстный менеджер для подключения к БД"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def init_database():
    """Инициализация базы данных"""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                full_name TEXT NOT NULL,
                login TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        
        # Таблица категорий
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')
        
        # Таблица производителей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS manufacturers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')
        
        # Таблица поставщиков
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')
        
        # Таблица единиц измерения
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS units (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')
        
        # Таблица товаров
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                unit_id INTEGER NOT NULL,
                price REAL NOT NULL CHECK (price >= 0),
                supplier_id INTEGER NOT NULL,
                manufacturer_id INTEGER NOT NULL,
                category_id INTEGER NOT NULL,
                discount REAL DEFAULT 0 CHECK (discount >= 0),
                quantity INTEGER DEFAULT 0 CHECK (quantity >= 0),
                description TEXT,
                image_path TEXT,
                FOREIGN KEY (unit_id) REFERENCES units(id),
                FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
                FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id),
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        ''')
        
        # Таблица пунктов выдачи
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pickup_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                address TEXT UNIQUE NOT NULL
            )
        ''')
        
        # Таблица заказов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_number INTEGER UNIQUE NOT NULL,
                order_date TEXT NOT NULL,
                delivery_date TEXT,
                pickup_point_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                pickup_code TEXT,
                status TEXT DEFAULT 'Новый',
                FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Таблица товаров в заказе
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        ''')
        
        # Индексы
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_products_supplier ON products(supplier_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id)')


# ============= Функции для товаров =============

def get_all_products():
    """Получить все товары"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                p.id, p.article, p.name, p.price, p.discount, p.quantity,
                p.description, p.image_path,
                u.name as unit_name,
                s.name as supplier_name,
                m.name as manufacturer_name,
                c.name as category_name,
                s.id as supplier_id,
                m.id as manufacturer_id,
                c.id as category_id,
                u.id as unit_id
            FROM products p
            JOIN units u ON p.unit_id = u.id
            JOIN suppliers s ON p.supplier_id = s.id
            JOIN manufacturers m ON p.manufacturer_id = m.id
            JOIN categories c ON p.category_id = c.id
            ORDER BY p.id
        ''')
        return [dict(row) for row in cursor.fetchall()]


def get_product_by_id(product_id):
    """Получить товар по ID"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                p.id, p.article, p.name, p.price, p.discount, p.quantity,
                p.description, p.image_path,
                u.id as unit_id, u.name as unit_name,
                s.id as supplier_id, s.name as supplier_name,
                m.id as manufacturer_id, m.name as manufacturer_name,
                c.id as category_id, c.name as category_name
            FROM products p
            JOIN units u ON p.unit_id = u.id
            JOIN suppliers s ON p.supplier_id = s.id
            JOIN manufacturers m ON p.manufacturer_id = m.id
            JOIN categories c ON p.category_id = c.id
            WHERE p.id = ?
        ''', (product_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def add_product(product_data):
    """Добавить товар"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (
                article, name, unit_id, price, supplier_id,
                manufacturer_id, category_id, discount, quantity, description, image_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            product_data['article'], product_data['name'], product_data['unit_id'],
            product_data['price'], product_data['supplier_id'], product_data['manufacturer_id'],
            product_data['category_id'], product_data['discount'], product_data['quantity'],
            product_data.get('description', ''), product_data.get('image_path', '')
        ))
        return cursor.lastrowid


def update_product(product_id, product_data):
    """Обновить товар"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE products SET
                article = ?, name = ?, unit_id = ?, price = ?,
                supplier_id = ?, manufacturer_id = ?, category_id = ?,
                discount = ?, quantity = ?, description = ?, image_path = ?
            WHERE id = ?
        ''', (
            product_data['article'], product_data['name'], product_data['unit_id'],
            product_data['price'], product_data['supplier_id'], product_data['manufacturer_id'],
            product_data['category_id'], product_data['discount'], product_data['quantity'],
            product_data.get('description', ''), product_data.get('image_path', ''), product_id
        ))


def delete_product(product_id):
    """Удалить товар"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM order_items WHERE product_id = ?', (product_id,))
        if cursor.fetchone()[0] > 0:
            return False
        cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
        return True


def search_products(search_text, supplier_id=None):
    """Поиск товаров"""
    with get_connection() as conn:
        cursor = conn.cursor()
        query = '''
            SELECT 
                p.id, p.article, p.name, p.price, p.discount, p.quantity,
                p.description, p.image_path,
                u.name as unit_name,
                s.name as supplier_name,
                m.name as manufacturer_name,
                c.name as category_name,
                s.id as supplier_id
            FROM products p
            JOIN units u ON p.unit_id = u.id
            JOIN suppliers s ON p.supplier_id = s.id
            JOIN manufacturers m ON p.manufacturer_id = m.id
            JOIN categories c ON p.category_id = c.id
            WHERE p.name LIKE ? OR p.article LIKE ? OR p.description LIKE ?
               OR s.name LIKE ? OR m.name LIKE ? OR c.name LIKE ?
        '''
        params = [f'%{search_text}%'] * 6
        
        if supplier_id:
            query += ' AND p.supplier_id = ?'
            params.append(supplier_id)
        
        query += ' ORDER BY p.id'
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def get_products_sorted(order_by, ascending=True):
    """Получить отсортированные товары"""
    valid_columns = {'price': 'p.price', 'quantity': 'p.quantity'}
    if order_by not in valid_columns:
        return get_all_products()
    
    sort_direction = 'ASC' if ascending else 'DESC'
    
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(f'''
            SELECT 
                p.id, p.article, p.name, p.price, p.discount, p.quantity,
                p.description, p.image_path,
                u.name as unit_name,
                s.name as supplier_name,
                m.name as manufacturer_name,
                c.name as category_name
            FROM products p
            JOIN units u ON p.unit_id = u.id
            JOIN suppliers s ON p.supplier_id = s.id
            JOIN manufacturers m ON p.manufacturer_id = m.id
            JOIN categories c ON p.category_id = c.id
            ORDER BY {valid_columns[order_by]} {sort_direction}
        ''')
        return [dict(row) for row in cursor.fetchall()]


# ============= Справочники =============

def get_categories():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, name FROM categories ORDER BY name')
        return [dict(row) for row in cursor.fetchall()]


def get_suppliers():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, name FROM suppliers ORDER BY name')
        return [dict(row) for row in cursor.fetchall()]


def get_manufacturers():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, name FROM manufacturers ORDER BY name')
        return [dict(row) for row in cursor.fetchall()]


def get_units():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, name FROM units ORDER BY name')
        return [dict(row) for row in cursor.fetchall()]


def get_pickup_points():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, address FROM pickup_points ORDER BY address')
        return [dict(row) for row in cursor.fetchall()]


def get_all_users():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, role, full_name, login FROM users ORDER BY id')
        return [dict(row) for row in cursor.fetchall()]


# ============= Пользователи =============

def get_user_by_login(login):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, role, full_name, login, password FROM users WHERE login = ?', (login,))
        row = cursor.fetchone()
        return dict(row) if row else None


# ============= Заказы =============

def get_all_orders():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                o.id, o.order_number, o.order_date, o.delivery_date,
                o.pickup_code, o.status,
                p.address as pickup_address,
                u.full_name as user_name,
                u.id as user_id
            FROM orders o
            JOIN pickup_points p ON o.pickup_point_id = p.id
            JOIN users u ON o.user_id = u.id
            ORDER BY o.order_date DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]


def get_order_by_id(order_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                o.id, o.order_number, o.order_date, o.delivery_date,
                o.pickup_code, o.status, o.pickup_point_id, o.user_id,
                p.address as pickup_address,
                u.full_name as user_name
            FROM orders o
            JOIN pickup_points p ON o.pickup_point_id = p.id
            JOIN users u ON o.user_id = u.id
            WHERE o.id = ?
        ''', (order_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def get_order_items(order_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                oi.id, oi.quantity,
                p.id as product_id, p.article, p.name, p.price, p.discount
            FROM order_items oi
            JOIN products p ON oi.product_id = p.id
            WHERE oi.order_id = ?
        ''', (order_id,))
        return [dict(row) for row in cursor.fetchall()]


def add_order(order_data, items):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO orders (
                order_number, order_date, delivery_date, pickup_point_id,
                user_id, pickup_code, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            order_data['order_number'], order_data['order_date'],
            order_data.get('delivery_date'), order_data['pickup_point_id'],
            order_data['user_id'], order_data.get('pickup_code', ''),
            order_data.get('status', 'Новый')
        ))
        order_id = cursor.lastrowid
        
        for item in items:
            cursor.execute('''
                INSERT INTO order_items (order_id, product_id, quantity)
                VALUES (?, ?, ?)
            ''', (order_id, item['product_id'], item['quantity']))
        
        return order_id


def update_order(order_id, order_data):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE orders SET
                order_number = ?, order_date = ?, delivery_date = ?,
                pickup_point_id = ?, user_id = ?, pickup_code = ?, status = ?
            WHERE id = ?
        ''', (
            order_data['order_number'], order_data['order_date'],
            order_data.get('delivery_date'), order_data['pickup_point_id'],
            order_data['user_id'], order_data.get('pickup_code', ''),
            order_data.get('status', 'Новый'), order_id
        ))


def update_order_items(order_id, items):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM order_items WHERE order_id = ?', (order_id,))
        for item in items:
            cursor.execute('''
                INSERT INTO order_items (order_id, product_id, quantity)
                VALUES (?, ?, ?)
            ''', (order_id, item['product_id'], item['quantity']))


def delete_order(order_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM orders WHERE id = ?', (order_id,))


# ============= Экспорт базы данных =============

def export_database_dump(output_path="database_dump.sql"):
    """Экспорт всей базы данных в SQL файл"""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("-- ===========================================\n")
            f.write("-- Дамп базы данных Мир Игрушек\n")
            f.write(f"-- Создан: {__import__('datetime').datetime.now()}\n")
            f.write("-- ===========================================\n\n")
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
            tables = [row[0] for row in cursor.fetchall()]
            
            for table in tables:
                f.write(f"\n-- Table: {table}\n")
                cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'")
                create_sql = cursor.fetchone()[0]
                f.write(f"{create_sql};\n\n")
                
                cursor.execute(f"SELECT * FROM {table}")
                rows = cursor.fetchall()
                
                if rows:
                    col_names = [description[0] for description in cursor.description]
                    
                    for row in rows:
                        values = []
                        for value in row:
                            if value is None:
                                values.append("NULL")
                            elif isinstance(value, (int, float)):
                                values.append(str(value))
                            else:
                                escaped = str(value).replace("'", "''")
                                values.append(f"'{escaped}'")
                        
                        f.write(f"INSERT INTO {table} ({', '.join(col_names)}) VALUES ({', '.join(values)});\n")
                    f.write("\n")
    
    return output_path


def backup_database_to_csv(output_dir="backup"):
    """Экспорт всех таблиц в CSV файлы"""
    import csv
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    with get_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = [row[0] for row in cursor.fetchall()]
        
        for table in tables:
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            
            if rows:
                col_names = [description[0] for description in cursor.description]
                
                csv_path = os.path.join(output_dir, f"{table}.csv")
                with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    writer.writerow(col_names)
                    writer.writerows(rows)
    
    return output_dir