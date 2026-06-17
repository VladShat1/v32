"""
Инициализация базы данных
Запуск: python init_db.py
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config_db import init_database

if __name__ == "__main__":
    print("Инициализация базы данных...")
    init_database()
    print("База данных успешно инициализирована!")