import sys
import os
from database import get_connection

def run_test():
    print(">>> Проверка связи с базой данных...")
    try:
        conn = get_connection()
        print(">>> Успех! Соединение установлено.")
        conn.close()
    except Exception as e:
        print("\n[!] ОШИБКА ПОДКЛЮЧЕНИЯ:")
        print(f"Текст ошибки: {e}")
        print("\n--- Мысли вслух ---")
        print("Хм, почему он пишет, что не хватает данных для входа?")
        print("Надо проверить, видит ли Python мой файл .env...")
        print(f"Текущая папка: {os.getcwd()}")

if __name__ == "__main__":
    run_test()
