# -*- coding: utf-8 -*-
import csv #для вывода информации в csv
from datetime import datetime #для перевода даты
import requests #для запросов
import time #для задержки между запросоми
import pandas as pd
import os
import re
from tqdm import trange, tqdm

# загрузка списка ключевых для поиска
df = pd.read_excel(f"Ключевые слова для групп.xlsx", sheet_name='Лист1')
data = list(df['Город']) + list(df['Регион']) + list(df['Прочие'])
group_key_words = []
[group_key_words.append(x) for x in data if x not in group_key_words]

# для работы с VK API
user_token = "vk1.a.8R0RxjwcPqf717y5XUkKUSC0TKe6Ay8nMobNxDF6-0xRAxJTi9cSraLjI7G8zt6JMrqzFmJHtnjtQK_SMJ75FWmBeZoT3EeA4VIql-_b3f27S_Xi2GldetfQAhROELdV_Qoawj1g2mS-xNfQYG349PSMjECCa7eY2xzFgqIu8wSwNxHRiKt3n462bGjpUhYZTojg-93RTCgoD8YNAWDaDg"
api_version = 5.131

# чтение и создание файлов csv
# file_dir = os.path.split(__file__)[0].replace('\\', '/')
try:
    groups_df = pd.read_excel(f"groups_stat6.xlsx", sheet_name='Лист1')
    # pd.read_csv(f"{file_dir}/groups.csv", delimiter='\t', encoding='utf-16') # old
except:
    groups_df = pd.DataFrame(columns=('Локализация', 'Домен')) # new


# через api vk вызываем список групп по ключевому слову
def get_list_of_groups(q, os):
    response = requests.get('https://api.vk.com/method/search.getHints',
                            params={'access_token': user_token,
                                    'v': api_version,
                                    'q': q,
                                    'limit': 100,
                                    'offset': os,
                                    'filters': "groups,publics,events"})

    items = response.json()['response']['items']
    for i in range(len(items)):
        if ((items[i]["type"] in ("group", "public", "event")) 
            and (items[i]["group"]["screen_name"] not in list_of_groups) 
            and ("auto" not in items[i]["group"]["screen_name"])
            and ("avto" not in items[i]["group"]["screen_name"])
            and ("baraholka" not in items[i]["group"]["screen_name"])
            and ("arend" not in items[i]["group"]["screen_name"])):
            group_name = items[i]["group"]["screen_name"]
            list_of_groups.append(group_name)
            groups_df.loc[len(groups_df.index)] = [q, group_name]

    
    return response.json()['response']['count']



# получение списка групп
list_of_groups = []

for key in tqdm(group_key_words[1000:]):
    group_count = 0
    for group_offset in range(0, 300, 100):
        try:
            group_count += get_list_of_groups(key, group_offset)
        except:
            break
        time.sleep(0.3)
        
    print(f'key: {key}, group_count: {group_count}')
    # сохранение
    groups_df = groups_df.drop_duplicates(subset=['Домен'])
    # groups_df.to_csv(f'groups_stat.csv', sep='\t', index= False, encoding="utf-16")
    groups_df.to_excel(f"groups_stat6.xlsx", sheet_name='Лист1', index=False)

    
print("unique groups count: ", len(list_of_groups))

# # настройка списка доменов
# # Сделано 0-415, 500-600, 1000-1175 (525/1175)
# lower = 415
# upper = 1010
# list_of_groups = list_of_groups[lower:upper]
# list_of_groups_loc = list_of_groups_loc[lower:upper]