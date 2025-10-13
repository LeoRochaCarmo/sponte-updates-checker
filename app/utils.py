from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from webdriver_manager.chrome import ChromeDriverManager
from time import sleep
from tqdm import tqdm
import pandas as pd
import pyperclip
from datetime import date, datetime, timedelta

situacoes_aula_xpaths = {
    'presenca': '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[1]/td/span/label',
    'falta': '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[3]/td/span/label',
    'em_aberto': '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[4]/td/span/label'
}

# Functions definition

def open_driver():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    # options.add_argument('--disable-gpu')
    options.add_argument('window-size=1920,1080')
    # options.add_argument('--disable-extensions')
    # options.add_argument('--remote-debugging-port=9222')

    service = Service(ChromeDriverManager().install())

    driver = webdriver.Chrome(options=options, service=service)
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

def clear_filters(driver, wait):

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

    numbers_initial_date = datetime.strftime(initial_date, '%d/%m/%Y').replace('/', '')
    numbers_final_date = datetime.strftime(final_date, '%d/%m/%Y').replace('/', '')

    dates_elements = [initial_date_element, final_date_element]
    dates_options = [numbers_initial_date, numbers_final_date]

    for i, date_element in enumerate(dates_elements):
        date_element.clear()
        date_element.send_keys(Keys.CONTROL, 'A')
        date_element.send_keys(dates_options[i])
        
        if xpath == situacoes_aula_xpaths.get('em_aberto') and date_element == dates_elements[1]:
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

def collect_open_lessons(driver, progress_callback=None):
    open_lessons_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
    num_of_registers = len(open_lessons_rows)

    df_open_lessons = pd.DataFrame(columns=['Aluno', 'Data'])

    for id, i in enumerate(tqdm(range(2, num_of_registers))):
        student_name = open_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
        next_class_date = open_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text

        df_open_lessons.loc[id] = [student_name, next_class_date]

        if progress_callback:
            progress_callback(id + 1, num_of_registers - 2)

    return df_open_lessons

def collect_present_lessons(driver, progress_callback=None):
    present_lessons_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
    num_of_registers = len(present_lessons_rows)

    df_present_lessons = pd.DataFrame(columns=['Aluno', 'Data', 'Lição'])

    for id, i in enumerate(tqdm(range(2, num_of_registers))):
        student_name = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
        class_date = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text
        lesson = present_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[10]').text
        df_present_lessons.loc[id] = [student_name, class_date, lesson]


        if progress_callback:
            progress_callback(id + 1, num_of_registers - 2)

    return df_present_lessons

def collect_missed_lessons(driver, progress_callback=None):
    missed_lessons_rows = driver.find_elements(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr')
    num_of_registers = len(missed_lessons_rows)

    df_missed_lessons = pd.DataFrame(columns=['Aluno', 'Data'])

    for id, i in enumerate(range(2, num_of_registers)):
        student_name = missed_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[1]').text
        next_class_date = missed_lessons_rows[i].find_element(By.XPATH, f'//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[{i}]/td[2]').text

        df_missed_lessons.loc[id] = [student_name, next_class_date]
        if progress_callback:
            progress_callback(id + 1, num_of_registers - 2)

    return df_missed_lessons
   