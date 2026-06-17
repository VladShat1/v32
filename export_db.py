"""
Экспорт базы данных
Запуск: python export_db.py
"""

import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config_db import export_database_dump, backup_database_to_csv


def print_database_stats():
    """Вывод статистики базы данных"""
    from config_db import get_all_products, get_all_orders, get_all_users
    
    products = get_all_products()
    orders = get_all_orders()
    users = get_all_users()
    
    print(f"👥 Пользователей: {len(users)}")
    print(f"📦 Товаров: {len(products)}")
    print(f"📋 Заказов: {len(orders)}")
    
    total_quantity = sum(p.get('quantity', 0) for p in products)
    total_value = sum(p.get('price', 0) * p.get('quantity', 0) * (1 - p.get('discount', 0)/100) for p in products)
    
    print(f"📊 Общее количество товаров на складе: {total_quantity} шт.")
    print(f"💰 Общая стоимость товаров: {total_value:.2f} руб.")


def main():
    print("\n" + "=" * 50)
    print("    Экспорт базы данных Мир Игрушек")
    print("=" * 50 + "\n")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    print("📊 Статистика базы данных:")
    print("-" * 30)
    print_database_stats()
    
    print("\n" + "-" * 30)
    print("\nВыберите тип экспорта:")
    print("1. SQL дамп")
    print("2. CSV бэкап")
    print("3. Всё вместе")
    print("4. Выход")
    
    choice = input("\nВаш выбор (1-4): ").strip()
    
    if choice == '1':
        filename = f"database_dump_{timestamp}.sql"
        export_database_dump(filename)
        print(f"\n✅ Дамп сохранен: {filename}")
        
    elif choice == '2':
        dirname = f"backup_{timestamp}"
        backup_database_to_csv(dirname)
        print(f"\n✅ CSV бэкап сохранен в папку: {dirname}")
        
    elif choice == '3':
        sql_file = f"database_dump_{timestamp}.sql"
        export_database_dump(sql_file)
        
        csv_dir = f"backup_{timestamp}"
        backup_database_to_csv(csv_dir)
        
        print(f"\n✅ Полный бэкап завершен!")
        print(f"📁 SQL дамп: {sql_file}")
        print(f"📁 CSV бэкап: {csv_dir}/")
        
    else:
        print("До свидания!")
        return
    
    print("\n" + "=" * 50)
    print("    Экспорт завершен успешно!")
    print("=" * 50)


if __name__ == "__main__":
    main()