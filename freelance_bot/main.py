import os
import time
import sqlite3
import hashlib
import logging
import feedparser
import telegram
import requests
import sys
from googletrans import Translator

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

# ТОЛЬКО ЭТИ ДВА ИСТОЧНИКА
RSS_FEEDS = [
    "https://freelancehunt.com/projects.rss",
    "https://djinni.co/jobs/rss/?primary_keyword=Python"
]

KEYWORDS = ['python', 'бот', 'bot', 'скрипт', 'script', 'парсинг', 'parsing', 'автоматизация', 'automation', 'n8n', 'api', 'ai', 'telegram', 'разработка', 'backend', 'developer']
STOP_WORDS = ['senior', 'lead', 'director', 'architect', 'москва', 'россия', 'рф', 'php', 'ruby', 'rails', 'french', 'spanish']

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)

bot = telegram.Bot(token=TOKEN)
translator = Translator()

def init_db():
    conn = sqlite3.connect('orders.db')
    conn.execute('CREATE TABLE IF NOT EXISTS orders (hash TEXT PRIMARY KEY, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')
    conn.commit()
    conn.close()

def is_good(text):
    text_lower = text.lower()
    if any(stop in text_lower for stop in STOP_WORDS): return False
    return any(word in text_lower for word in KEYWORDS)

def translate_safe(text):
    try:
        return translator.translate(text, dest='ru').text
    except:
        return text

def scan():
    logger.info("📡 ЧИСТЫЙ ПОИСК: Только Freelancehunt и Djinni...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    all_jobs = []
    for url in RSS_FEEDS:
        try:
            resp = requests.get(url, headers=headers, timeout=20)
            feed = feedparser.parse(resp.content)
            for entry in feed.entries[:15]:
                all_jobs.append({'title': entry.get('title', ''), 'link': entry.get('link', ''), 'src': url.split('/')[2]})
        except: pass

    conn = sqlite3.connect('orders.db')
    found = 0
    for job in all_jobs:
        h = hashlib.sha256(job['link'].encode()).hexdigest()
        if not conn.execute('SELECT 1 FROM orders WHERE hash=?', (h,)).fetchone():
            if is_good(job['title']):
                translated = translate_safe(job['title'])
                msg = f"🔥 <b>НОВЫЙ ЗАКАЗ</b>\n\n📝 <b>{translated}</b>\n<i>({job['title']})</i>\n\n📍 <b>Источник:</b> {job['src']}\n🔗 <a href='{job['link']}'>ОТКРЫТЬ ОБЪЯВЛЕНИЕ</a>"
                try:
                    bot.send_message(chat_id=CHANNEL_ID, text=msg, parse_mode='HTML')
                    conn.execute('INSERT INTO orders (hash) VALUES (?)', (h,))
                    conn.commit()
                    found += 1
                    time.sleep(2)
                except: pass
    conn.close()
    logger.info(f"Цикл завершен. Найдено: {found}. Пауза 30 мин.")

if __name__ == "__main__":
    init_db()
    while True:
        try: scan()
        except: pass
        time.sleep(1800)
