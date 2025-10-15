import streamlit as st
from utils import *

welcome = """

# Checagem Semanal Sponte

Interface desenvolvida para automatizar a verificação dos registros que foram atualizados ou não durante a semana.

"""

st.markdown(welcome)

col1, col2 = st.columns(2, vertical_alignment='center', gap='medium')
with col1:
    login = st.text_input('Login:')

with col2:
    password = st.text_input('Senha:', type='password')

col1, col2 = st.columns(2, vertical_alignment='center', gap='medium')
with col1:
    initial_date = st.date_input(
        'Data Inicial:',
        value=None,
        format='DD/MM/YYYY')

with col2:
    end_date = st.date_input(
        'Data Final:',
        value=None,
        format='DD/MM/YYYY')
            
if login and password and initial_date and end_date:
    if st.button('Iniciar'):
        # driver, wait = open_driver()
        driver, wait = open_driver_local()
        with st.spinner('Fazendo login...'):
            log_in(driver, login, password, wait)
        
        with st.spinner('Coletando alunos ativos...'):
            students_df = create_students_df(driver)
            students_df.to_csv('../data/ativos.csv', index=False)

        with st.spinner('Acessando registros dos alunos...'):
            access_interactive(driver, wait)
        
        def update_progress(current, total):
            percent = int(current / total * 100)
            progress_bar.progress(percent)

        dfs_registers = []

        for i, filter_type in enumerate(filters_types):
            with st.spinner(f'Filtrando {filter_type}...'):
                class_status = list(class_status_xpaths.keys())[i]
                filters_selection(driver, 
                              class_status_xpaths[class_status],
                              initial_date,
                              end_date,
                              wait)
                wait_to_load(wait)

            with st.spinner(f'Coletando {filter_type}...'):
                progress_bar = st.progress(0)
                df = collect_registers(driver, update_progress)
                progress_bar.empty()
                dfs_registers.append(df)

        for i, df in enumerate(dfs_registers):
            class_status = list(class_status_xpaths.keys())[i]
            df.to_csv(f'../data/df_{class_status}.csv', index=False)


