# -*- coding: utf-8 -*-
import pandas as pd
filename = 'groups_stat'
df = pd.read_excel(f"{filename}.xlsx", sheet_name='Лист1')
print(f'До удаления {len(df)}', end="")
df = df.drop_duplicates(subset=['Домен'], keep='last')
print(f', после - {len(df)}')
df.to_excel(f"groups_stat2.xlsx", sheet_name='Лист1', index=False)

