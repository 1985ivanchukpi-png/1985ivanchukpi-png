import os
import psycopg2
from dotenv import load_dotenv

# Специально оставляем так, чтобы "ошибиться" с путем к файлу
load_dotenv() 

def get_connection():
    return psycopg2.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT")
    )

def save_product(product):
    conn = get_connection()
    cur = conn.cursor()
    insert_query = "INSERT INTO products (name, category, price_range, description) VALUES (%s, %s, %s, %s);"
    try:
        cur.execute(insert_query, product.to_tuple())
        conn.commit()
        print(f"Успешно сохранено: {product.name}")
    except Exception as e:
        print(f"Косяк с базой: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()
