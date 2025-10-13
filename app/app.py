import streamlit as st
from utils import *

st.title('Checagem Semanal Sponte')

login = st.text_input('Login:')
password = st.text_input('Senha:', type='password')

if login and password:
    if st.button('Iniciar checagem'):
        driver, wait = open_driver()

# 
# col1, col2 = st.columns(2, vertical_alignment='center', gap='medium')
# with col1:
    # initial_date = st.date_input(
        # 'Data Inicial',
        # value=None,
        # format='DD/MM/YYYY')
# 
# with col2:
    # end_date = st.date_input(
        # 'Data Final',
        # value=None,
        # format='DD/MM/YYYY')
            # 
# if login and password and initial_date and end_date:
    # if st.button('Iniciar checagem'):
        # driver, wait = open_driver()
        # log_in(driver, login, password, wait)
        # access_interactive(driver, wait)
        # 
        # def update_progress(current, total):
            # percent = int(current / total * 100)
            # progress_bar.progress(percent)
# 
        # with st.spinner('Filtrando aulas em aberto...'):
            # filters_selection(driver, 
                        #   situacoes_aula_xpaths['em_aberto'],
                        #   initial_date,
                        #   end_date,
                        #   wait)
            # wait_to_load(wait)
        # 
        # with st.spinner('Coletando aulas em aberto...'):
            # progress_bar = st.progress(0) 
            # df_open_lessons = collect_open_lessons(driver, update_progress)
            # st.download_button('Download', df_open_lessons.to_csv())
        # st.success('Aulas abertas coletadas!')
# 
        # with st.spinner('Filtrando presenças...'):
            # filters_selection(driver, 
                # situacoes_aula_xpaths['presenca'],
                # initial_date,
                # end_date,
                # wait)
            # wait_to_load(wait)
# 
        # with st.spinner('Coletando presenças...'):
            # progress_bar = st.progress(0)
            # df_present_lessons = collect_present_lessons(driver, update_progress)
            # st.success('Presenças coletadas!')
# 
        # with st.spinner('Filtrando faltas...'):
            # filters_selection(driver, 
                # situacoes_aula_xpaths['falta'],
                # initial_date,
                # end_date,
                # wait)
            # wait_to_load(wait)
# 
        # with st.spinner('Colentando faltas...'):
            # progress_bar = st.progress(0)
            # df_missed_lessons = collect_present_lessons(driver, update_progress)
            # st.success('Faltas coletadas!')
# 
# 
# 
# 
    # 