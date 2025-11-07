import requests
import json
from time import time, sleep 
import pandas as pd
from tqdm import trange
import datetime as DT
import gspread
import pytz
import random

url = f"https://wordstat.yandex.ru/wordstat/api/search"

headers = {
    "accept": "*/*",
    "accept-encoding": "gzip, deflate, br, zstd",
    "accept-language": "en-US,en;q=0.9,ru;q=0.8",
    "connection": "keep-alive",
    "content-length": "767",
    "content-type": "application/json",
    "cookie": "yashr=3871312181729767547; receive-cookie-deprecation=1; font_loaded=YSv1; skid=4779394231740686007; my=YwA=; amcuid=6346220601741763657; yandex_login=leoncox24; is_gdpr=0; yandexuid=3743931641741364146; yuidss=3743931641741364146; ymex=1754397704.oyu.38121551742716801#2066114330.yrts.1750754330; gdpr=0; _ym_uid=1722327923887176979; _ym_d=1752160049; is_gdpr_b=COOeNhDiywIoAg==; yabs-dsp=mts_banner.LTZ3RXIzQ2ZUaUs1UmFUZFB5X00xUQ==; L=AgACakJpckJjWVFib3l1XG9yVVNVakgFWFMYWBcWGll6.1756980063.16269.362792.4f25ea15fa5c1711a09c5205522f67f6; Cookie_check=CheckCookieCheckCookie; yp=2072340063.udn.cDpsZW9uY294MjQ%3D#1758531724.szm.1_25:2048x1280:2032x1111; i=5GZXYgJ4FJRrmpWEDwwbNmvkIZFJspvm/ap6xUiGL1JpIdECQLR8YKtqrAb9VpCsNc3JJ7shKW2o67an8z7gwAV4ir0=; ya-wordstat-tour=true; ya-wordstat-webmaster-banner-viewed=true; Session_id=3:1759833764.5.0.1756980062997:3g-SWw:cfa7.1.2:1|1893686876.-1.2.3:1756980062|3:11269380.642040.w8WMBhE8eQDyeBcAgcZbwb1_GYw; sessar=1.1193492.CiCYV4m-OpJTovTItJZOaLFuH7R4k3RMzHkJsrm7u2rC2Q.CHPUx81WsCdUt2uTNOhVVdVbJWq5O5O5pu33kjMfsyI; sessionid2=3:1759833764.5.0.1756980062997:3g-SWw:cfa7.1.2:1|1893686876.-1.2.3:1756980062|3:11269380.642040.fakesign0000000000000000000; ys=udn.cDpsZW9uY294MjQ%3D#c_chck.315222827; _ym_isad=2; _yasc=7V72IPSIW/58PeyBq+pOcDEQksDPbK5ErCu5m3Zs5d1RHkholGgNIghndfa+N2IfFpuRBq0BZA1FaQ==; _ym_visorc=b; bh=EkEiQ2hyb21pdW0iO3Y9IjE0MCIsICJOb3Q9QT9CcmFuZCI7dj0iMjQiLCAiR29vZ2xlIENocm9tZSI7dj0iMTQwIhoDeDg2Ig4xNDAuMC43MzM5LjIwOCoCPzAyAiIiOgkiV2luZG93cyJCBjE5LjAuMEoCNjRSWyJDaHJvbWl1bSI7dj0iMTQwLjAuNzMzOS4yMDgiLCJOb3Q9QT9CcmFuZCI7dj0iMjQuMC4wLjAiLCJHb29nbGUgQ2hyb21lIjt2PSIxNDAuMC43MzM5LjIwOCJaAj8wYMW4lMcGah7cyuH/CJLYobEDn8/h6gP7+vDnDev//fYP/rzPhwg=",
    "host": "wordstat.yandex.ru",
    "origin": "https://wordstat.yandex.ru",
    "referer": "https://wordstat.yandex.ru/?region=all&view=table&words=",
    "sec-ch-ua": "'Chromium';v='140', 'Not=A?Brand';v='24', 'Google Chrome';v='140'",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "'Windows'",
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"
}
excel_name = "Ключевые слова ТОП-55"
df = pd.read_excel(f"{excel_name}.xlsx", sheet_name='Лист1')

for k in range(len(df))[0:1]:
    key_word = df.loc[k, 'Ключевое слово']
    session = requests.Session()

    request_body = {
        "currentDevice": "desktop,phone,tablet",
        "currentGraphType": "month",
        "currentMapType": "all",
        "filters": {
            "region": "all",
            "tableType": "popular"
        },
        "searchValue": key_word,
        "startDate": "01.10.2023",
        "endDate": "30.09.2025",
        "text": {
            "graph": {
                "title": "История запросов «»",
                "disclaimer": "Для каждой даты с 01.10.2023 по 30.09.2025 мы посчитали отношение числа запросов «» к среднему числу таких запросов за весь период.\\nГрафик показывает, как отличается дневное количество запросов от среднего значения."
            },
            "map": {
                "title": "",
                "disclaimer": ""
            },
            "table": {
                "title": "",
                "disclaimer": ""
            }
        }
    }

    json_data = json.loads(json.dumps(request_body))
    for i in range(5):
        try:
            response = session.post(url, headers=headers, json=json_data, timeout=5) #, timeout=15
            data = response.json()
            stat = data['graph']['images']['timeSeries']['preparedValues']['absolute'][-12:]
            print(k, key_word, stat)
            for m in range(len(stat)):
                df.iloc[k, 2+m] = stat[m]['y']

            df.to_excel(f"{excel_name}2.xlsx", sheet_name='Лист1', index=False)
            break
        except:
            print(f"Error {i}")
        
        sleep(5)
        