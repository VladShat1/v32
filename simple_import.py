import sqlite3
import os
import csv

# Удаляем старую БД
if os.path.exists("mir_igrushek.db"):
    os.remove("mir_igrushek.db")
    print("Старая БД удалена")

# Создаём новую БД
conn = sqlite3.connect("mir_igrushek.db")
cursor = conn.cursor()

# Создаём таблицу пользователей
cursor.execute('''
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        login TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        full_name TEXT
    )
''')

# Создаём таблицу товаров
cursor.execute('''
    CREATE TABLE products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        article TEXT,
        name TEXT NOT NULL,
        unit TEXT,
        price REAL NOT NULL,
        supplier TEXT,
        manufacturer TEXT,
        category TEXT,
        discount REAL DEFAULT 0,
        stock INTEGER DEFAULT 0,
        description TEXT,
        photo TEXT
    )
''')

# Создаём таблицу заказов
cursor.execute('''
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number INTEGER,
        order_date TEXT,
        delivery_date TEXT,
        pickup_point TEXT,
        client_name TEXT,
        pickup_code TEXT,
        status TEXT
    )
''')

cursor.execute('''
    CREATE TABLE order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_article TEXT,
        quantity INTEGER
    )
''')

cursor.execute('''
    CREATE TABLE pickup_points (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        address TEXT UNIQUE
    )
''')

print("Таблицы созданы")

# Ручное добавление пользователей из вашего Excel (данные которые я вижу)
users_data = [
    ("94d5ous@gmail.com", "uzWC67", "Admin", "Ворсин Петр Евгеньевич"),
    ("uth4iz@mail.com", "2L6KZG", "Admin", "Старикова Елена Павловна"),
    ("yzls62@outlook.com", "JlFRCZ", "Admin", "Одинцов Серафим Артёмович"),
    ("1diph5e@tutanota.com", "8ntwUp", "Manager", "Михайлюк Анна Вячеславовна"),
    ("tjde7c@yahoo.com", "YOyhfR", "Manager", "Ситдикова Елена Анатольевна"),
    ("wpmrc3do@tutanota.com", "RSbvHv", "Manager", "Никифорова Весения Николаевна"),
    ("5d4zbu@tutanota.com", "rwVDh9", "Client", "Степанов Михаил Артёмович"),
    ("ptec8ym@yahoo.com", "LdNyos", "Client", "Ворсин Петр Евгеньевич"),
    ("1qz4kw@mail.com", "gynQMT", "Client", "Старикова Елена Павловна"),
    ("4np6se@mail.com", "AtnDjr", "Client", "Сазонов Руслан Германович"),
]

for login, password, role, full_name in users_data:
    cursor.execute('''
        INSERT INTO users (login, password, role, full_name)
        VALUES (?, ?, ?, ?)
    ''', (login, password, role, full_name))
    print(f"Добавлен: {login} - {role} - {full_name}")

# Добавляем тестовые товары (если нет Excel)
test_products = [
    ("PMEZMH", "Детский игровой набор машинок Щенячий патруль", "шт.", 1414, "Pikeshop", "ABSпластик", "Игровой набор", 22, 50, "Детский набор машинок", "1.jpg"),
    ("BPV4MM", "Конструктор Гарри Поттер Сова Букля", "шт.", 771, "Playbig", "ABSпластик", "Конструктор", 15, 26, "Коллекционная модель", "2.jpg"),
    ("JVL42J", "Музыкальные инструменты для детей", "шт.", 2750, "Playbig", "BambiniFelici", "Детский музыкальный инструмент", 15, 0, "Музыкальное чудо", "3.jpg"),
    ("F895RB", "Машинка игрушка диско шар", "шт.", 368, "Knauf", "ABSпластик", "Машинка", 6, 7, "Светящаяся музыкальная машина", "4.jpg"),
    ("3XBOTN", "Игровой набор Hot Wheels", "шт.", 3426, "Knauf", "BambiniFelici", "Игровой набор", 10, 21, "Уникальная игра", "5.jpg"),
    ("3L7RCZ", "Игровой набор с деревянными машинками", "шт.", 7400, "Knauf", "Junion", "Игровой набор", 15, 0, "Большая игрушечная парковка", "6.jpg"),
    ("S72AM3", "Синтезатор детский с микрофоном", "шт.", 1749, "CHILITOY", "Junion", "Детский музыкальный инструмент", 10, 35, "Компактный инструмент", "7.jpg"),
    ("2G3280", "Деревянный игровой набор JUNION", "шт.", 1624, "Vinylon", "Junion", "Игровой набор", 9, 20, "Стройплощадка Кран-Паркс", "8.jpg"),
    ("MIO8YV", "Музыкальная игрушка интерактивная Пульт", "шт.", 305, "Vinylon", "BambiniFelici", "Детский музыкальный инструмент", 9, 31, "Интерактивная игрушка", "9.jpg"),
    ("UER2QD", "Большой набор опытов и экспериментов", "шт.", 2506, "Vinylon", "BambiniFelici", "Игровой набор", 8, 27, "Набор опытов 14 в 1", "10.jpg"),
]

for product in test_products:
    cursor.execute('''
        INSERT INTO products (article, name, unit, price, supplier, manufacturer, 
                             category, discount, stock, description, photo)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', product)
print(f"Добавлено товаров: {len(test_products)}")

# Добавляем пункты выдачи
pickup_points = [
    "420151, г. Лесной, ул. Вишневая, 32",
    "125061, г. Лесной, ул. Подгорная, 8",
    "630370, г. Лесной, ул. Шоссейная, 24",
]

for address in pickup_points:
    cursor.execute('INSERT OR IGNORE INTO pickup_points (address) VALUES (?)', (address,))
print(f"Добавлено пунктов выдачи: {len(pickup_points)}")

# Добавляем тестовые заказы
test_orders = [
    (1, "2025-02-27", "2025-04-20", "Степанов Михаил Артёмович", "901", "Завершен"),
    (2, "2024-09-28", "2025-04-21", "Ворсин Петр Евгеньевич", "902", "Завершен"),
    (3, "2025-03-21", "2025-04-22", "Старикова Елена Павловна", "903", "Завершен"),
]

for order in test_orders:
    cursor.execute('''
        INSERT INTO orders (order_number, order_date, delivery_date, client_name, pickup_code, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', order)
print(f"Добавлено заказов: {len(test_orders)}")

conn.commit()

# Проверка
print("\n=== Пользователи в БД ===")
cursor.execute("SELECT id, login, password, role, full_name FROM users")
for row in cursor.fetchall():
    print(f"Login: {row[1]}, Pass: {row[2]}, Role: {row[3]}, Name: {row[4]}")

conn.close()
print("\nИмпорт завершён!")