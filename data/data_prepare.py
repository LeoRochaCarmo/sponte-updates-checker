#%%

import pandas as pd
import datetime

df_em_aberto = pd.read_csv('df_em_aberto.csv')
df_em_aberto['data'] = df_em_aberto['data'].apply( lambda x: pd.to_datetime(x, format='%d/%m/%Y', errors='coerce').date())
df_em_aberto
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

#%%
date_to_compare = datetime.datetime(2025, 10, 11).date()


#%%
def status_df(df_date, date_to_compare):
    if pd.isna(df_date):
        return 'Sem Registros'
    elif df_date > date_to_compare:
        return 'Atualizado'
    else:
        return 'Desatualizado'

df_merged['status'] = df_merged['data'].apply(status_df, args=(date_to_compare,))

df_merged

#%%

df_merged.groupby('status').count()


# %%


