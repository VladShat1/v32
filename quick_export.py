"""
Быстрый экспорт базы данных
Запуск: python quick_export.py
"""

import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config_db import export_database_dump

if __name__ == "__main__":
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"db_dump_{timestamp}.sql"
    
    print(f"🚀 Экспорт базы данных в {filename}...")
    export_database_dump(filename)
    
    print(f"\n✅ Готово! Файл: {filename}")