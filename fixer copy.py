import pandas as pd
import os
from collections import Counter
import re

filename = 'post_statistic_s4'
file_dir = os.path.split(__file__)[0].replace('\\', '/')
df = pd.read_csv(f"{file_dir}/{filename}.csv", delimiter='\t', encoding='utf-16')
df = df.drop_duplicates(subset=['Пост'], keep='last')
group_list_fixed_df = pd.DataFrame(columns=('Локализация', 'Домен группы VK')) # new

count = 0
for i in range(len(df)):
    if re.search(r"wall\d", df['Ссылка на пост'][i], re.IGNORECASE):
        district = df['Локализация'][i]
        domain = df['Домен группы VK'][i]
        count+=1
        group_list_fixed_df.loc[len(group_list_fixed_df.index)] = district, domain
print(count)
group_list_fixed_df = group_list_fixed_df.drop_duplicates(subset=['Домен группы VK'], keep='last')
group_list_fixed_df.to_csv(f'{file_dir}/group_list_fixed.csv', sep='\t', index= False, encoding="utf-16")



# подсчет кол-ва вхождений каждого элемента в список
# new_df = pd.DataFrame(columns=('Локализация', 'Домен группы VK', 'Частота')) # new
# old_df = pd.read_csv(f"{file_dir}/group_list_s3.csv", delimiter='\t', encoding='utf-16')
# counter = Counter(df['Домен группы VK']).most_common(400)
# for elem in counter:
#     for i in range(len(old_df)):
#         if elem[0] == old_df['Домен группы VK'][i]:
#             district = old_df['Локализация'][i]
#             break
#     new_df.loc[len(new_df.index)] = district, elem[0], elem[1]
# print(len(counter))
# new_df = new_df.sort_values(by=['Частота'], ascending=False)
# new_df.to_csv(f'{file_dir}/group_list_s4.csv', sep='\t', index= False, encoding="utf-16")