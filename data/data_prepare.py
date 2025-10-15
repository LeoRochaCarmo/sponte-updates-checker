#%%

import pandas as pd
import datetime

df_em_aberto = pd.read_csv('df_em_aberto.csv')
df_em_aberto['data'] = pd.to_datetime(df_em_aberto['data'], format='%d/%m/%Y')

#%%

df_em_aberto.sort_values()

#%%

df_em_aberto_filtrado = df_em_aberto.sort_values('aluno').drop_duplicates(subset=['aluno'], keep='first').reset_index()
df_em_aberto_filtrado

#%%

df_ativos = pd.read_csv('ativos.csv')
df_ativos

#%%

df_merged = df_ativos.merge(df_em_aberto_filtrado, how='left', left_on='Nome', right_on='aluno')
df_merged = df_merged[['Nome', 'data', 'licao']]
df_merged.sort_values('Nome')

#%%

df_ativos.sort_values('Nome')

#%%
date_to_compare = datetime.datetime(2025, 10, 11)

df_merged['status'] = 'Atualizado'

#%%

df_merged['status'] = df_merged['data'].apply(
    lambda x: 'Atualizado' if x > date_to_compare else 'Desatualizado')

df_merged

#%%

df_merged.groupby('status').count()

#%%

df_ativos



