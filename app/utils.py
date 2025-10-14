from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from time import sleep
from tqdm import tqdm
import pandas as pd
import os
import pyperclip
from datetime import date, datetime, timedelta
from sqlalchemy import create_engine

filters_types = ['aulas em aberto', 'presenças', 'faltas']

class_status_xpaths = {
    'em_aberto': '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[4]/td/span/label',
    'presenca': '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[1]/td/span/label',
    'falta': '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[3]/td/span/label'
}

# Functions definition
def open_driver():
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
    
    options.binary_location = '/usr/bin/chromium'
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('window-size=1920,1080')

    service = Service('/usr/bin/chromedriver')

    driver = webdriver.Chrome(options=options, service=service)
    driver.get('https://www.sponteweb.com.br/')
    wait = WebDriverWait(driver, 30)
    return driver, wait

def open_driver_local():
    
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

    # options.add_argument('--headless=new')
    # options.add_argument('window-size=1920,1080')
    driver = webdriver.Chrome(options=options)
    driver.get('https://www.sponteweb.com.br/')
    wait = WebDriverWait(driver, 30)
    return driver, wait

def log_in(driver, username, password, wait):
    driver.find_element(By.XPATH, '//*[@id="txtLogin"]').send_keys(username)
    driver.find_element(By.XPATH, '//*[@id="txtSenha"]').send_keys(password)
    sleep(1)
    driver.find_element(By.XPATH, '//*[@id="btnok"]').click()

    return wait.until(EC.presence_of_all_elements_located((By.XPATH, '//*[@id="menuNovo"]/li[2]/a')))

def access_interactive(driver, wait):
    driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[2]/a').click()
    sleep(.5)
    driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[2]/ul/li[17]/a').click()
    sleep(1)
    driver.find_element(By.XPATH, '//*[@id="menuNovo"]/li[2]/ul/li[17]/ul/li[1]/a').click()
    wait.until(EC.visibility_of_element_located((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_lblFiltrosRapidos"]')))
    sleep(1)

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

    numbers_initial_date = datetime.strftime(initial_date, '%d/%m/%Y').replace('/', '')
    numbers_final_date = datetime.strftime(final_date, '%d/%m/%Y').replace('/', '')

    dates_elements = [initial_date_element, final_date_element]
    dates_options = [numbers_initial_date, numbers_final_date]

    for i, date_element in enumerate(dates_elements):
        date_element.clear()
        date_element.send_keys(Keys.CONTROL, 'A')
        date_element.send_keys(dates_options[i])
        
        if xpath == class_status_xpaths.get('em_aberto') and date_element == dates_elements[1]:
            numbers_final_date = datetime.strftime(final_date + timedelta(days=7), '%d/%m/%Y').replace('/', '')
            date_element.clear()
            date_element.send_keys(Keys.CONTROL, 'A')
            date_element.send_keys(numbers_final_date)

        if i == len(dates_elements) - 1:
            date_element.send_keys(Keys.ENTER)

    sleep(1)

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

def wait_to_load(wait):
    wait.until(EC.invisibility_of_element_located((By.ID, 'processing-modal')))
    sleep(.5)
    
def check_status(next_date):
    next_date = datetime.strptime(next_date, '%d/%m/%Y').date()
    current_date = date.today()
    start_of_current_week = current_date - timedelta(days=2)

    if next_date > start_of_current_week:
        return 'Atualizado'

    else:
        return 'Desatualizado'

def collect_registers(driver, progress_callback=None):
    registers_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
    num_of_registers = len(registers_rows)

    df_registers = pd.DataFrame(columns=['aluno', 'data', 'licao'])

    for id, i in enumerate(tqdm(range(2, num_of_registers))):
        student_name = registers_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
        class_date = registers_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text
        lesson = registers_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[10]').text

        df_registers.loc[id] = [student_name, class_date, lesson]

        if progress_callback:
            progress_callback(id + 1, num_of_registers - 2)

    return df_registers

def create_database():
    engine = create_engine('sqlite:///..//data//database.db')
    return engine

def df_to_sql(df, name):
    engine = create_database()
    df.to_sql({name}, 
              con=engine, 
              if_exists='replace',
              index=False)
    

def download_students_report(driver, condicao_cadastral):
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
    driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input').send_keys(condicao_cadastral, Keys.ENTER)


    # Processo para exportar o arquivo
    driver.find_element(By.XPATH, '//*[@id="ctl00_ctl00_ContentPlaceHolder1_chkExportar"]').click()
    driver.find_element(By.XPATH, '//*[@id="select2-ctl00_ctl00_ContentPlaceHolder1_cmbTipoExportacao-container"]').click()
    driver.find_element(By.XPATH, '/html/body/span/span/span[1]/input').send_keys('Excel Tabulado', Keys.ENTER, Keys.PAGE_DOWN)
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

def create_students_df(driver):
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

