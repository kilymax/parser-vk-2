import pandas as pd
import os
from collections import Counter
from tqdm import tqdm, trange
import time #для задержки между запросоми
import requests #для запросов
import json


credentials = json.load(open('./credentials.json', encoding="utf-8"))
user_token = credentials['vk_tokens']['anya']
api_version = 5.199

def drop_dubs_csv(folder_path):
    csv_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) 
                if f.endswith(('.csv')) and os.path.isfile(os.path.join(folder_path, f))]
    common_dub_count = 0
    common_count = 0
    for file in tqdm(csv_files):
        df = pd.read_csv(file, delimiter='\t', encoding='utf-16')
        init_len = len(df.index)
        df = df.drop_duplicates(subset=['Пост'], keep='last')
        df.to_csv(file, sep='\t', index= False, encoding="utf-16")
        print(f'{file}: до - {init_len}, после - {len(df.index)}')
        common_dub_count += (init_len - len(df.index))
        common_count += len(df.index)
    print(f'Общее количество удаленных дубликатов {common_dub_count}, уникальных строк {common_count}')

def drop_dubs_excel(folder_path):
    excel_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) 
                if f.endswith(('.xlsx')) and os.path.isfile(os.path.join(folder_path, f))]
    common_init_count = 0
    common_after_drop_count = 0
    for file in tqdm(excel_files):
        try:
            df = pd.read_excel(file, sheet_name='Лист1')
            init_len = len(df.index)
            df = df.drop_duplicates(subset=['Пост'], keep='last')
            after_drop = len(df.index)
            common_init_count = common_init_count + (init_len - after_drop)
            common_after_drop_count += after_drop
            new_filename = file.split('/')[-1].replace('.xlsx', f'_({after_drop}).xlsx')
            df.to_excel(f"./data/s2/dub_dropped/{new_filename}", sheet_name='Лист1', index=False)
            print(f'{file}: до - {init_len}, после - {after_drop}')
        except:
            print(f" Ошибка с файлом {file}")

    print(f'Общее количество удаленных дубликатов {common_init_count}, уникальных строк {common_after_drop_count}')

def merge_csv(folder_path):
    csv_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) 
                if f.endswith(('.csv')) and os.path.isfile(os.path.join(folder_path, f))]
    df_target = pd.read_csv(csv_files[0], delimiter='\t', encoding='utf-16')
    for file in tqdm(csv_files[1:]):
        df_target = pd.concat([df_target, pd.read_csv(file, delimiter='\t', encoding='utf-16')], ignore_index=True)

    df_target.to_csv(f'{folder_path}\common_post_stat_s1_final.csv', sep='\t', index= False, encoding="utf-16")
    print(f'Объединено {len(csv_files)} CSV-файлов. Общее количество уникальных строк {len(df_target.index)}')

def merge_excel(folder_path, p):
    excel_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) 
                if f.endswith(('.xlsx')) and os.path.isfile(os.path.join(folder_path, f))]
    df_target = pd.read_excel(excel_files[0], sheet_name='Лист1')
    for file in tqdm(excel_files[1:]):
        df_target = pd.concat([df_target, pd.read_excel(file, sheet_name='Лист1')], ignore_index=True)
    before = len(df_target.index)
    df_target = df_target.drop_duplicates(subset=['Пост'], keep='last')
    # df_target.to_excel(f'{folder_path}\post_stat_part_{p}.xlsx', sheet_name='Лист1', index=False)
    df_target.to_csv(f'{folder_path}\common_post_stat.csv', sep='\t', index= False, encoding="utf-16")

    print(f'Объединено {len(excel_files)} EXCEL-файлов. Общее количество строк {before}, после удаления дубликатов - {len(df_target.index)}')

# подсчет кол-ва вхождений каждого элемента в список
def aggregate(csv_file_name):
    target_df = pd.DataFrame(columns=('Локализация', 'Ссылка на группу', 'Частота')) # new
    old_df = pd.read_csv(f"{csv_file_name}.csv", delimiter='\t', encoding='utf-16')
    counter = Counter(old_df['Ссылка на группу']).most_common(10)
    for elem in counter:
        for i in trange(len(old_df)):
            if elem[0] == old_df['Ссылка на группу'][i]:
                district = old_df['Локализация'][i]
                break
        target_df.loc[len(target_df.index)] = district, elem[0], elem[1]
    print(len(counter))
    target_df = target_df.sort_values(by=['Частота'], ascending=False)
    target_df.to_csv(f'{csv_file_name}_aggregated2.csv', sep='\t', index= False, encoding="utf-16")


def aggregate_improved(csv_file_name):
    # Чтение данных
    old_df = pd.read_csv(f"{csv_file_name}.csv", delimiter='\t', encoding='utf-16')
    
    # Группировка и агрегация за один проход
    result_df = (old_df.groupby(['Ссылка на группу'])
                 .size()
                 .reset_index(name='Частота')
                 .nlargest(30000, 'Частота'))
    
    # Сохранение
    result_df.to_csv(f'{csv_file_name}_aggregated.csv', sep='\t', index=False, encoding="utf-16")
    print(f"Обработано {len(result_df)} записей")


def make_aggr_column(csv_file_name):
    old_df = pd.read_csv(f"{csv_file_name}.csv", delimiter='\t', encoding='utf-16')
    old_df['Группировка'] = 'opa'
    for i in trange(len(old_df.index)):
        old_df.loc[i, 'Группировка'] = old_df.loc[i, 'Ключевое слово'] + '_' + old_df.loc[i, 'Ссылка на группу']
    old_df.to_csv(f'{csv_file_name}_updated.csv', sep='\t', index= False, encoding="utf-16")


def show_head(csv_file_name):
    old_df = pd.read_csv(f"{csv_file_name}.csv", delimiter='\t', encoding='utf-16')
    print(old_df.head(20))


def get_group_info(d):
    response = requests.get('https://api.vk.com/method/groups.getById',
                            params={'access_token': user_token,
                                    'v': api_version,
                                    'group_id': d,
                                    })
    
    try:
        name = response.json()['response']['groups'][0]['name']
        return name
    except:
        error = response.json()['error']
        if error['error_code'] == 29:
            print(error['error_msg'])
            time.sleep(10)
            get_group_info(d)

def update_group_names(csv_file_name):
    old_df = pd.read_csv(f"{csv_file_name}_named.csv", delimiter='\t', encoding='utf-16')
    for i in trange(len(old_df)):
        if  old_df.loc[i, 'Домен'] == '-' or  old_df.loc[i, 'Название'] == '-':
            domain = old_df.loc[i, 'Ссылка на группу'].replace(f"https://vk.com/", "")
            old_df.loc[i, 'Домен'] = domain
            group_name = get_group_info(domain)
            old_df.loc[i, 'Название'] = group_name
            time.sleep(0.2)
            if i%1000 == 999:
                print('Saved')
                old_df.to_csv(f'{csv_file_name}_named.csv', sep='\t', index=False, encoding="utf-16")
    old_df.to_csv(f'{csv_file_name}_named.csv', sep='\t', index=False, encoding="utf-16")
    
def location_back(target_group_file_excel, old_group_excel):
    target_group_df = pd.read_excel(f"{target_group_file_excel}.xlsx", sheet_name='Лист1')
    old_group_df = pd.read_excel(f"{old_group_excel}.xlsx", sheet_name='Лист1')
    target_group_df['Локализация'] = '-'
    len1, len2 = len(target_group_df), len(old_group_df)
    for i in trange(len1):
        for j in range(len2):
            if target_group_df.loc[i, 'Домен'] == old_group_df.loc[j, 'Домен']:
                target_group_df.loc[i, 'Локализация'] = old_group_df.loc[j, 'Локализация']
    target_group_df.to_excel(f"{target_group_file_excel}_localized.xlsx", sheet_name='Лист1', index=False)
    
def location_back_optimized(target_group_file_excel, old_group_excel):
    # Загружаем данные
    target_group_df = pd.read_excel(f"{target_group_file_excel}.xlsx", sheet_name='Лист1')
    old_group_df = pd.read_excel(f"{old_group_excel}.xlsx", sheet_name='Лист1')

    # Объединяем таблицы по полю 'Домен'
    merged_df = target_group_df.merge(
        old_group_df[['Домен', 'Локализация']],
        on='Домен',
        how='left',
        suffixes=('', '_old')
    )

    # Если локализация не найдена — ставим '-'
    merged_df['Локализация'] = merged_df['Локализация'].fillna('-')

    # Сохраняем результат
    merged_df.to_excel(f"{target_group_file_excel}_localized.xlsx", sheet_name='Лист1', index=False)


def split_to_parts(filepath, row_in_part):
    df = pd.read_csv(f"{filepath}.csv", delimiter='\t', encoding='utf-16')
    length = len(df)
    print(f"Всего строк {length}")
    lower = 0
    for i in range(length//row_in_part):
        upper = lower + row_in_part
        if i == length//row_in_part-1:
            print(lower, 'END')
            df[lower:].to_excel(f"{filepath}_part{i+1}.xlsx", sheet_name='Лист1', index=False)
        else:
            print(lower, upper)
            df[lower:upper].to_excel(f"{filepath}_part{i+1}.xlsx", sheet_name='Лист1', index=False)
        lower += row_in_part
    

    


    

    
# ============================================ ТОЧКА ВХОДА ===================================================

folder_path = './data/s2'
# merge_csv(folder_path)
# drop_dubs_csv(folder_path)
# drop_dubs_excel(folder_path)

# for i in range(1, 2):
#     print(f"folder - part{i}")
#     folder_path = f'./data/s2/dub_dropped/part{i}'
#     merge_excel(folder_path, i)

csv_file_name = 'data/aggr_post_stat_s1_final'
# aggregate_improved(csv_file_name)
# make_aggr_column(csv_file_name)
# show_head(csv_file_name)
# update_group_names(csv_file_name)

filepath = "data\s2\dub_dropped\part1\common_post_stat"
split_to_parts(filepath, 268863)


target_excel = './data/group_s2'
old_group_excel = './groups_stat'
# location_back_optimized(target_excel, old_group_excel)




