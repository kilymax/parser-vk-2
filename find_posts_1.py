# -*- coding: utf-8 -*-
import csv #для вывода информации в csv
from datetime import datetime #для перевода даты
import requests #для запросов
import time #для задержки между запросоми
import pandas as pd
import os
import re
from tqdm import trange
import json
import sys

credentials = json.load(open('./credentials.json', encoding="utf-8"))

# ======================================================================= ПАРАМЕТРЫ =============================================================================
thread = 1
user_token = credentials['vk_tokens']['ilya']
api_version = 5.199

"""

"""
start_offset = 0
stop_offset = 1000
date_limit = 2023

current_range = (4785, 4950)

group_list_filename = 'group_s2' 
keyword_list_filename = 'Ключевые слова ТОП-55'
result_filename = f'post_stat_s1_{current_range[0]}-{current_range[1]}'
# ======================================================================= ПАРАМЕТРЫ =============================================================================


# через api vk вызываем статистику постов определенного сообщества
def get_wall_posts_from_group(d, os):
    response = requests.get('https://api.vk.com/method/wall.get',
                            params={'access_token': user_token,
                                    'v': api_version,
                                    'domain': d,
                                    'count': 100,
                                    'offset': os,
                                    # 'filter': str('owner')
                                    }).json()
    try:
        data = response['response']['items']
        return data
    except:
        try: 
            time.sleep(1)
            data = response['response']['items']
            return data
        except:
            print(f' Проблемка с этой группой!! {response}')
            return []

def exist_check(filename):
    if os.path.exists(filename):
        return True
    else:
        return False

# загружаем данные по группам
groups_df = pd.read_excel(f"{group_list_filename}.xlsx", sheet_name='Лист1')
group_list_length = len(groups_df)

# загружаем данные по ключевым словам
keyword_df = pd.read_excel(f"{keyword_list_filename}.xlsx", sheet_name='Лист2')
keyword_list_length = len(list(keyword_df['Ключ']))
print(f'Всего ключевых слов {keyword_list_length}')

# try:
#     posts_df = pd.read_excel(f"{result_filename}.xlsx", sheet_name='Лист1')
#     # posts_df = pd.read_csv(f"{result_filename}.csv", delimiter='\t', encoding='utf-16') # old
# except:
posts_df = pd.DataFrame(columns=('Ключевое слово', 'Локализация', 'Название  группы VK', 'Ссылка на группу', 'Пост', 'Ссылка на пост', 'Год публикации', 'Лайки', 'Комментарии', 'Репосты', 'Просмотры')) # new

init_count = len(posts_df.index)
print(f"Начальное количество строк {init_count}")

counter = 0
part = 1
# получение списка постов каждой группы и статистики
for k in range(group_list_length)[current_range[0]:current_range[1]]: # группа  
    domain = groups_df.loc[k, 'Домен']
    group_link = f"https://vk.com/{domain}"
    isNotEmptyPostPackage = True
    date_overflow = False
    print(f'Домен {k+1}/{group_list_length} - {domain} ({len(posts_df.index)})')
    for post_offset in trange(start_offset, stop_offset, 100): # offset по постам
        if date_overflow:
            break
        # time.sleep(0.1)
        post_package = get_wall_posts_from_group(domain, post_offset)
        if len(post_package) != 0:
            for j in range(keyword_list_length): # по ключевым словам
                if date_overflow:
                    break
                for i in range(len(post_package)): # по постам
                    text = post_package[i]['text'].replace('\n', ' ')
                    if len(re.findall(rf" {keyword_df.loc[j, 'Ключ']}", text, re.IGNORECASE)) > 0:
                        new_index = len(posts_df.index)
                        key_word = keyword_df.loc[j, 'Ключевое слово']
                        link = 'https://vk.com/wall'+str(post_package[i]["owner_id"])+'_'+str(post_package[i]["id"])
                        date = datetime.fromtimestamp(post_package[i]['date']).strftime("%Y") #"%Y-%m-%d %H:%M"
                        if int(date) < date_limit:
                            # print(f'Достигнута нижняя граница по дате ({date_limit} год)')
                            date_overflow = True
                            break
                        likes = post_package[i]['likes']['count']
                        comments = post_package[i]['comments']['count']
                        reposts = post_package[i]['reposts']['count']
                        
                        try:
                            views = post_package[i]['views']['count']
                        except:
                            views = 'N/A'
                        posts_df.loc[new_index, 'Ключевое слово'] = key_word
                        posts_df.loc[new_index, 'Локализация'] = groups_df.loc[k, 'Локализация']
                        posts_df.loc[new_index, 'Название  группы VK'] = groups_df.loc[k, 'Название']
                        posts_df.loc[new_index, 'Ссылка на группу'] = group_link
                        posts_df.loc[new_index, 'Пост'] = text
                        posts_df.loc[new_index, 'Ссылка на пост'] = link
                        posts_df.loc[new_index, 'Год публикации'] = date
                        posts_df.loc[new_index, 'Лайки'] = likes
                        posts_df.loc[new_index, 'Комментарии'] = comments
                        posts_df.loc[new_index, 'Репосты'] = reposts
                        posts_df.loc[new_index, 'Просмотры'] = views
                        counter += 1
        else:
            # print(f'Вероятно, недостаточно постов. post_offset {post_offset}')
            isNotEmptyPostPackage = False
            break

    # # сохранение в файл
    # if len(posts_df.index) > 50000:
    #     # posts_df = posts_df.drop_duplicates(subset=['Пост'], keep='last') # эта хуйня ломает логику
    #     while True:
    #         if exist_check(f"./data/s2/{result_filename}_t{thread}_p{part}.xlsx"):
    #             part+=1
    #         else:
    #             break
    #     print(f" СОХРАНЕНИЕ В T{thread}-P{part} | Кол-во строк {len(posts_df.index)}\n")
    #     posts_df.to_excel(f"./data/s2/{result_filename}_t{thread}_p{part}.xlsx", sheet_name='Лист1', index=False)
    #     posts_df = posts_df[0:0]


# posts_df = posts_df.drop_duplicates(subset=['Пост'], keep='last')
print(f" СОХРАНЕНИЕ В T{thread}-P{part} | Было {init_count} | Стало {len(posts_df.index)} | Общее количество = {counter}\n")
posts_df.to_excel(f"./data/s2/{result_filename}_t{thread}_p{part}.xlsx", sheet_name='Лист1', index=False)
# posts_df.to_csv(f'{result_filename}_{part}.csv', sep='\t', index= False, encoding="utf-16")
