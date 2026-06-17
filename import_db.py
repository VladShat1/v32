"""
Восстановление базы данных из дампа
Запуск: python import_db.py <файл_дампа.sql>
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config_db import get_connection

def import_database_dump(dump_path):
    """Импорт базы данных из SQL дампа"""
    if not os.path.exists(dump_path):
        print(f"Ошибка: файл {dump_path} не найден!")
        return False
    
    with get_connection() as conn:
        cursor = conn.cursor()
        
        with open(dump_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()
            
            statements = sql_script.split(';')
            
            for statement in statements:
                statement = statement.strip()
                if statement and not statement.startswith('--'):
                    try:
                        cursor.execute(statement)
                    except Exception as e:
                        print(f"Ошибка: {e}")
                        return False
        
        conn.commit()
    
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python import_db.py <файл_дампа.sql>")
        sys.exit(1)
    
    dump_file = sys.argv[1]
    
    print(f"Восстановление базы данных из {dump_file}...")
    
    if import_database_dump(dump_file):
        print("✅ Восстановление завершено успешно!")
    else:
        print("❌ Ошибка при восстановлении!")
        sys.exit(1)