from curl_cffi import requests

sites = {
    "Work.ua": "https://www.work.ua/jobs-python/",
    "Rabota.ua": "https://robota.ua/ru/zapros/python/ukraine"
}

for name, url in sites.items():
    try:
        # Имитируем Chrome 120
        response = requests.get(url, impersonate="chrome120", timeout=15)
        print(f"{name}: Статус {response.status_code}")
        if response.status_code == 200:
            print(f"  [OK] Доступ есть. Длина страницы: {len(response.text)}")
        else:
            print(f"  [BLOCK] Ошибка доступа или капча.")
    except Exception as e:
        print(f"{name}: Ошибка подключения: {e}")
