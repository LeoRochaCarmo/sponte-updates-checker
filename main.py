#%%

from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from time import sleep
from tqdm import tqdm
import pandas as pd
import pyperclip
from datetime import date, datetime, timedelta
from app.utils import class_status_xpaths
from sqlalchemy import create_engine

#%%
# Functions definition

def access_interactive(driver):
    driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[2]/a').click()
    sleep(.5)
    driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[2]/ul/li[17]/a').click()
    sleep(1)
    driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[2]/ul/li[17]/ul/li[1]/a').click()
    wait.until(EC.visibility_of_element_located((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_lblFiltrosRapidos"]')))
    sleep(1)

def clear_filters(driver):

    # Esperar botão de filtrar
    wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_btnFiltroRapido_div"]/div/center/span')))
    sleep(.5)

    driver.find_element(By.XPATH, '//*[@id="select2-ctl00_ContentPlaceHolder1_tab_tabGrid_cmbFuncionarioFR-container"]').click()
    teacher_input = driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input')
    teacher_input.send_keys('Selecione', Keys.ENTER)

    thirty_days_ago = timedelta(days=30)
    check_date = date.today() - thirty_days_ago
    check_date = check_date.strftime('%d%m%Y')
    
    initial_date = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_wcdDataRapidoInicial_txtData"]')
    final_date = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_wcdDataRapidoFinal_txtData"]')

    dates = [initial_date, final_date]

    for i, date_element in enumerate(dates):
        actions = ActionChains(driver)
        actions.click(on_element=date_element)
        actions.key_down(Keys.CONTROL)
        actions.send_keys('A')
        actions.key_up(Keys.CONTROL)
        
        if i == 0:
            actions.send_keys(check_date)
            actions.perform()
            continue

        actions.send_keys(Keys.DELETE)
        actions.perform()

    
    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.TAB)

def filters_selection(driver, xpath, initial_date, final_date, wait):
    # Esperar botão de filtrar
    wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_btnFiltroRapido_div"]/div/center/span')))
    sleep(.5)

    # Escolha da situação da aula
    driver.find_element(By.XPATH, xpath).click()

    # Limpando campo do professor
    driver.find_element(By.XPATH, '//*[@id="select2-ctl00_ContentPlaceHolder1_tab_tabGrid_cmbFuncionarioFR-container"]').click()
    teacher_input = driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input')
    teacher_input.send_keys('Selecione', Keys.ENTER)

    initial_date_element = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_wcdDataRapidoInicial_txtData"]')
    final_date_element = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_wcdDataRapidoFinal_txtData"]')

    initial_date = datetime.strftime(initial_date, '%d/%m/%Y').replace('/', '')
    final_date = datetime.strftime(final_date, '%d/%m/%Y').replace('/', '')

    dates_elements = [initial_date_element, final_date_element]
    dates_options = [initial_date, final_date]

    for i, date_element in enumerate(dates_elements):
        date_element.clear()
        date_element.send_keys(Keys.CONTROL, 'A')
        date_element.send_keys(dates_options[i])
        
        if xpath == class_status_xpaths.get('em_aberto') and date_element == dates_elements[1]:
           date_element.clear()

        if i == len(dates_elements) - 1:
            date_element.send_keys(Keys.ENTER)
            
def safe_remove_iframe(driver):
    driver.execute_script(
        """
        const iframe = document.getElementById('userguiding-launcher');
        if (iframe) iframe.remove();
        """
    )

def safe_find_student_field(driver):
    safe_remove_iframe(driver)
    return wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_acAlunoFR_acAlunoFRTextBox"]')))

def collect_student_name(driver, student_field):
    actions = ActionChains(driver)
    actions.click(student_field).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).perform()
    actions.key_down(Keys.CONTROL).send_keys('c').key_up(Keys.CONTROL).perform()
    
    student_name = pyperclip.paste()
    return student_name

def search_student(driver, student_id):
    search_student_field = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_acAlunoFR_acAlunoFRTextBox"]')
    search_student_field.click()
    sleep(.5)
    search_student_field.clear()
    sleep(.5)
    search_student_field.send_keys(student_id)
    sleep(1)
    search_student_field.send_keys(Keys.TAB)
    sleep(1)

    student_name = collect_student_name(driver, search_student_field)
    search_student_field.send_keys(Keys.ENTER)
    sleep(1)

    return student_name

def wait_to_load():
    wait.until(EC.invisibility_of_element_located((By.ID, 'processing-modal')))
    sleep(.5)

def collect_info(driver, student_id):

    # Selecionando botão "Em Aberto"
    sleep(1)
    open_button = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[4]/td/span/label')
    open_button.click()

    # Início da pesquisa
    try:
        student_name = search_student(driver, student_id)

        while student_name.isdigit():
            driver.refresh()
            clear_filters(driver)
            student_name = search_student(driver, student_id)
        
        wait_to_load()
        
        # Elemento que indica se tem aulas em aberto ou não
        driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[2]/td[1]')

        # Colentando data da próxima aula em aberto
        next_class_date = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[2]/td[2]').text 

        # Mudando filtro para as presenças
        presence_button = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[1]/td/span/label')
        presence_button.click()
        sleep(.5)
        filter_button = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_btnFiltroRapido_div"]/div/center/span')
        filter_button.click()
        sleep(.2)

        wait_to_load()
        
        # Verificação se existe alguma presença registrada
        try:
            # Colentando última lição estudada
            last_lesson = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[last()-1]/td[10]').text

        except:
            return 'Sem Presença', student_id, student_name

        # Tem presenças e aulas em aberto
        return student_id, student_name, last_lesson, next_class_date

    except:
        return 'Sem Registros', student_id, student_name
    
def check_status(next_date):
    next_date = datetime.strptime(next_date, '%d/%m/%Y').date()
    current_date = date.today()
    start_of_current_week = current_date - timedelta(days=2)

    if next_date > start_of_current_week:
        return 'Atualizado'

    else:
        return 'Desatualizado'

def wait_student_field_ready(driver):
    wait = WebDriverWait(driver, 20)

    # Espera o campo aparecer
    student_field = wait.until(
        EC.presence_of_element_located(
            (By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_acAlunoFR_acAlunoFRTextBox"]')
        )
    )

    # Espera o JavaScript indicar que o carregamento terminou
    wait.until(
        lambda d: d.execute_script("return typeof loadingacAlunoFR === 'undefined' || loadingacAlunoFR === false")
    )

    # Espera o campo estar habilitado
    wait.until(lambda d: student_field.is_enabled())

    return student_field

#%%

driver = webdriver.Chrome()
driver.get("https://www.sponteweb.com.br/Default.aspx")

wait = WebDriverWait(driver, 20)

#%%

students_ids = []

#%%


driver = webdriver.Chrome()
driver.get("https://www.sponteweb.com.br/Default.aspx")

wait = WebDriverWait(driver, 30)
  
# %%

df = pd.DataFrame(columns=['student_id', 'student_name', 'status', 'last_lesson'])

access_interactive(driver)

clear_filters(driver)

for i, student_id in enumerate(tqdm(students_ids)):
    info_students = collect_info(driver, str(student_id))

    if info_students[0] == 'Sem Registros':
        status, student_id, student_name = info_students
        df.loc[i] = [student_id, student_name, status, 'Sem Lição']

    elif info_students[0] == 'Sem Presença':
        student_id, student_name = info_students[1:]
        status = 'Desatualizado'
        df.loc[i] = [student_id, student_name, status, 'Sem Lição']

    else:
        student_id, student_name, last_lesson, next_class_date = info_students
        status = check_status(next_class_date)
        df.loc[i] = [student_id, student_name, status, last_lesson]

df

#%%

new_df = df[['student_name', 'status', 'last_lesson']]

new_df

#%%

# SEGUNDO ABORDAGEM (MAIS RÁPIDA)

access_interactive(driver)

clear_filters(driver)

#%%

# Coletando todas aulas em aberto em um período

open_lessons_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
num_of_registers = len(open_lessons_rows)

df_open_lessons = pd.DataFrame(columns=['Aluno', 'Data'])

for id, i in enumerate(range(2, num_of_registers)):
    student_name = open_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
    next_class_date = open_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text
    
    df_open_lessons.loc[id] = [student_name, next_class_date]

df_open_lessons
#%%

# Coletando todas faltas em um período

missed_lessons_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
num_of_registers = len(missed_lessons_rows)

df_missed_lessons = pd.DataFrame(columns=['Aluno', 'Data'])

for id, i in enumerate(range(2, num_of_registers)):
    student_name = missed_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
    next_class_date = missed_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text
    
    df_missed_lessons.loc[id] = [student_name, next_class_date]

df_missed_lessons

#%%

# Coletando todas presenças em um período

present_lessons_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
num_of_registers = len(present_lessons_rows)

df_present_lessons = pd.DataFrame(columns=['Aluno', 'Data', 'Lição'])

for id, i in enumerate(tqdm(range(2, num_of_registers))):
    student_name = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
    class_date = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text
    lesson = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[10]').text
    df_present_lessons.loc[id] = [student_name, class_date, lesson]

df_present_lessons

#%%

df_present_lessons['Data'] = (
    df_present_lessons['Data'].
    apply(lambda x: datetime.strptime(x, '%d/%m/%Y').date())
)

#%%

df_last_lessons = (df_present_lessons
                   .sort_values(['Aluno', 'Data'], ascending= [True, False])
                    .drop_duplicates('Aluno', keep='first', ignore_index=True)
                    )

#%%
# Aulas em Aberto

df_open_lessons['Data'] = pd.to_datetime(df_open_lessons['Data'], format='%d/%m/%Y')

df_next_lesson_date = (df_open_lessons.sort_values(['Aluno', 'Data'], ascending=[True, True])
                .drop_duplicates('Aluno', keep='first', ignore_index=True)
 )

# Data teste para comparação
date_test = datetime.strptime('2025-10-04', '%Y-%m-%d')

df_next_lesson_date['Status'] = (
    df_next_lesson_date['Data']
    .apply(lambda x: 'Atualizado' if x > date_test else 'Desatualizado')
)

df_next_lesson_date

#%%
access_interactive(driver)

#%%

present_lessons_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
num_of_registers = len(present_lessons_rows)

df_present_lessons = pd.DataFrame(columns=['Aluno', 'Data', 'Lição'])

for id, i in enumerate(tqdm(range(2, num_of_registers))):
    student_name = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
    class_date = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text
    lesson = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[10]').text
    df_present_lessons.loc[id] = [student_name, class_date, lesson]

df_present_lessons
# %%

def filters_selection(driver, xpath, initial_date, final_date, wait):
    # Esperar botão de filtrar
    wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_btnFiltroRapido_div"]/div/center/span')))
    sleep(.5)

    # Escolha da situação da aula
    driver.find_element(By.XPATH, xpath).click()

    # Limpando campo do professor
    driver.find_element(By.XPATH, '//*[@id="select2-ctl00_ContentPlaceHolder1_tab_tabGrid_cmbFuncionarioFR-container"]').click()
    teacher_input = driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input')
    teacher_input.send_keys('Selecione', Keys.ENTER)

    initial_date_element = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_wcdDataRapidoInicial_txtData"]')
    final_date_element = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_wcdDataRapidoFinal_txtData"]')

    initial_date = datetime.strftime(initial_date, '%d/%m/%Y').replace('/', '')
    final_date = datetime.strftime(final_date, '%d/%m/%Y').replace('/', '')

    dates_elements = [initial_date_element, final_date_element]
    dates_options = [initial_date, final_date]

    for i, date_element in enumerate(dates_elements):
        date_element.clear()
        date_element.send_keys(Keys.CONTROL, 'A')
        date_element.send_keys(dates_options[i])
        
        if xpath == class_status_xpaths.get('em_aberto') and date_element == dates_elements[1]:
           date_element.clear()

        if i == len(dates_elements) - 1:
            date_element.send_keys(Keys.ENTER)

#%%

driver = webdriver.Chrome()
driver.get("https://www.sponteweb.com.br/Default.aspx")

wait = WebDriverWait(driver, 20)
#%%
driver.refresh()
access_interactive(driver)

#%%
initial_date = datetime(2025, 10, 6)
final_date = datetime(2025, 10, 11)

filters_selection(driver, 
                  class_status_xpaths['presenca'],
                  initial_date,
                  final_date,
                  wait)

#%%

def collect_open_lessons(driver):
    open_lessons_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
    num_of_registers = len(open_lessons_rows)

    df_open_lessons = pd.DataFrame(columns=['Aluno', 'Data'])

    for id, i in enumerate(tqdm(range(2, num_of_registers))):
        student_name = open_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
        next_class_date = open_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text

        df_open_lessons.loc[id] = [student_name, next_class_date]

    
    return df_open_lessons

#%%

df_open_lessons = collect_open_lessons(driver)

#%%

engine = create_engine('postgresql+psycopg2://leo:1234@localhost:5432/wizard')
#%%

df_open_lessons.to_sql(
    name='present_lessons',
    con=engine,
    if_exists='replace',
    index=False
)

#%%

numero_1 = 0
numero_2 = 0

#%%

driver = webdriver.Chrome()
driver.get('https://www.sefaz.mt.gov.br/cte/qrcode?chCTe=51251007575651004812570130000887441117168907&tpAmb=1')

data_emissao = datetime.now().date()
uf_origem = driver.find_element(By.XPATH, '//*[@id="emitente"]/div/div[4]/div[2]').text
municipio_origem = driver.find_element(By.XPATH, '//*[@id="emitente"]/div/div[4]/div[2]').text
modal = driver.find_element(By.XPATH, '//*[@id="dadosCTe"]/div/div[6]/div[2]').text

df = pd.DataFrame(columns=['data_emissao', 'uf_origem', 'municipio_origem', 'modal'])

#%%

df.loc[0] = [data_emissao, uf_origem, municipio_origem, modal]

#%%

import os

download_dir = os.path.join(os.getcwd(), 'downloads')
os.makedirs(download_dir, exist_ok=True)

options = webdriver.ChromeOptions()
preferences = {
    "download.default_directory": download_dir, 
    "download.prompt_for_download": False,      
    "download.directory_upgrade": True,         
    "safebrowsing.enabled": True
}

options.add_experimental_option('prefs', preferences)

driver = webdriver.Chrome(options=options)
driver.get("https://www.sponteweb.com.br/Default.aspx")

#%%

# Baixando relatório de Ativos e Bolsistas

def download_students_report(driver, condicao_cadastral):
    driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[4]/a').click()
    driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[4]/ul/li[1]/a').click()
    driver.find_element(By.XPATH, '//*[@id="ctl00_ctl00_ContentPlaceHolder1_acp145_content_lnk150"]').click()
    driver.find_element(By.XPATH, '//*[@id="select2-ctl00_ctl00_ContentPlaceHolder1_tab_tabFiltros_ContentPlaceHolder2_tab_tabFiltro_cmbSituacao-container"]').click()
    driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input').send_keys(condicao_cadastral, Keys.ENTER)

    # Processo para exportar o arquivo
    driver.find_element(By.XPATH, '//*[@id="ctl00_ctl00_ContentPlaceHolder1_chkExportar"]').click()
    driver.find_element(By.XPATH, '//*[@id="select2-ctl00_ctl00_ContentPlaceHolder1_cmbTipoExportacao-container"]').click()
    driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input').send_keys('Excel Tabulado', Keys.ENTER)
    sleep(2)
    driver.find_element(By.XPATH, '//*[@id="ctl00_ctl00_ContentPlaceHolder1_btnGerar_div"]/div/center/span').click()
    sleep(5)

def rename_downloaded_file(condicao_cadastral):
    download_dir = os.path.join(os.getcwd(), 'downloads')
    origial_file_name = os.listdir(download_dir)[0]
    origial_file_path = os.path.join(download_dir, origial_file_name)
    
    new_file_name = f'{condicao_cadastral}.xls'
    new_file_path = os.path.join(download_dir, new_file_name)
    
    os.rename(origial_file_path, new_file_path)

    return new_file_path

def downloaded_file_to_df(condicao_cadastral):
    file_path = rename_downloaded_file(condicao_cadastral)
    df_downloaded_file = pd.read_excel(file_path, header=3)
    df_downloaded_file = df_downloaded_file[['Nome', 'NumeroMatricula']]
    df_downloaded_file['CondicaoCadastral'] = condicao_cadastral
    return df_downloaded_file

def create_students_df():
    dfs = []
    condicoes_cadastrais = ['Ativo', 'Bolsista']

    for condicao_cadastral in condicoes_cadastrais:
        download_students_report(driver, condicao_cadastral)
        file_path = rename_downloaded_file(condicao_cadastral)
        dfs.append(downloaded_file_to_df(condicao_cadastral))
        os.unlink(file_path)

    ativos_df, bolsistas_df = dfs
    students_df = pd.concat([ativos_df, bolsistas_df], ignore_index=True)
    students_df = students_df[students_df['Nome'] != 'Aluno teste Homologação']

    return students_df

#%%

students_df = create_students_df()

#%%

# Acessando relatórios
driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[4]/a').click()
driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[4]/ul/li[1]/a').click()
driver.find_element(By.XPATH, '//*[@id="ctl00_ctl00_ContentPlaceHolder1_acp145_content_lnk150"]').click()

# Scroll down
html = driver.find_element(By.TAG_NAME, 'html')
html.send_keys(Keys.PAGE_DOWN)
sleep(1)

# Filtrando por condição cadastral
driver.find_element(By.XPATH, '//*[@id="select2-ctl00_ctl00_ContentPlaceHolder1_tab_tabFiltros_ContentPlaceHolder2_tab_tabFiltro_cmbSituacao-container"]').click()
driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input').send_keys('Ativo', Keys.ENTER)


# Processo para exportar o arquivo
driver.find_element(By.XPATH, '//*[@id="ctl00_ctl00_ContentPlaceHolder1_chkExportar"]').click()
driver.find_element(By.XPATH, '//*[@id="select2-ctl00_ctl00_ContentPlaceHolder1_cmbTipoExportacao-container"]').click()
driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input').send_keys('Excel Tabulado', Keys.ENTER, Keys.PAGE_DOWN)
sleep(2)

driver.find_element(By.XPATH, '//*[@id="ctl00_ctl00_ContentPlaceHolder1_btnGerar_div"]/div/center/span').click()
sleep(5)

