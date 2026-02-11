from database import get_connection

def create_table():
    print(">>> Попытка №3: Окружение активно, типы данных исправлены. Запуск...")
    conn = get_connection()
    cur = conn.cursor()
    
    # Теперь всё четко: VARCHAR вместо STRING и все запятые на месте
    create_query = """
    CREATE TABLE IF NOT EXISTS products (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255),
        category TEXT,
        price_range VARCHAR(100),
        description TEXT
    );
    """
    try:
        cur.execute(create_query)
        conn.commit()
        print(">>> ТАБЛИЦА УСПЕШНО СОЗДАНА! База готова к работе.")
    except Exception as e:
        print(f"\n[!] КРИТИЧЕСКАЯ ОШИБКА: {e}")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    create_table()
