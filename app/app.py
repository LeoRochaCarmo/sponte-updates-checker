import streamlit as st
from utils import *

st.title('Checagem Sponte')

col1, col2 = st.columns(2, vertical_alignment='center', gap='medium')
with col1:
    login = st.text_input('Login:')

with col2:
    password = st.text_input('Senha:', type='password')

col1, col2 = st.columns(2, vertical_alignment='center', gap='medium')
with col1:
    initial_date = st.date_input(
        'Data Inicial',
        value=None,
        format='DD/MM/YYYY')

with col2:
    end_date = st.date_input(
        'Data Final',
        value=None,
        format='DD/MM/YYYY')
            
if login and password and initial_date and end_date:
    if st.button('Iniciar checagem'):
        driver, wait = open_driver()
        # driver, wait = open_driver_local()
        sleep(5)
        log_in(driver, login, password, wait)
        sleep(5)
        st.text('Login feito!')
        students_df = create_students_df(driver)

        st.dataframe(students_df)

        # st.dataframe(students_df)
        # access_interactive(driver, wait)
        # 
        # def update_progress(current, total):
            # percent = int(current / total * 100)
            # progress_bar.progress(percent)
# 
        # create_database()
# 
        # for i, filter_type in enumerate(filters_types):
            # with st.spinner(f'Filtrando {filter_type}...'):
                # class_status = list(class_status_xpaths.keys())[i]
                # filters_selection(driver, 
                            #   class_status_xpaths[class_status],
                            #   initial_date,
                            #   end_date,
                            #   wait)
                # wait_to_load(wait)
# 
            # with st.spinner(f'Coletando {filter_type}...'):
                # progress_bar = st.progress(0) 
                # df = collect_registers(driver, update_progress)
                # df_to_sql(df, list(class_status_xpaths.keys())[i])
    # 