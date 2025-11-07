import pandas as pd

df = pd.read_excel(f"post_stat_s1_0-20 part 1.xlsx", sheet_name='Лист1')
print(len(df))