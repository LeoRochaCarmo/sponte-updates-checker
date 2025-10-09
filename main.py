#%%

from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common.exceptions import NoSuchElementException
from time import sleep
import pandas as pd
import pyperclip
from datetime import date, datetime, timedelta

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
    student_field = safe_find_student_field(driver)
    student_field.clear()
    student_field.send_keys(student_id)
    sleep(1)
    student_field.send_keys(Keys.TAB)
    sleep(1)
    
    student_name = collect_student_name(driver, student_field)

    student_field.send_keys(Keys.ENTER)

    safe_find_student_field(driver)

    return student_name

def collect_info(driver, student_id):
    
    safe_find_student_field(driver)
    
    # pesquisa o aluno
    student_name = search_student(driver, student_id)

    sleep(2)

    try:
        # Checando se existe pelo menos um registro aberto
        driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[2]')
        
        # Esperando elemento aparecer
        wait.until(EC.visibility_of_element_located((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_lblFiltrosRapidos"]')))
        sleep(1)

        # Coletando data do primeiro registro aberto
        next_date = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[2]/td[2]').text
        sleep(1)

        safe_find_student_field(driver)

        # Acessando as presenças
        situacao_label = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[1]/td/span/label')))
        situacao_label.click()
        sleep(1.5)
        driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_btnFiltroRapido_div"]/div/center/span').click()
        sleep(3)

        try:
            situacao_label
            last_lesson_element = driver.find_element(By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_grd"]/tbody/tr[last()-1]/td[10]')
            last_lesson = last_lesson_element.text

            # if not last_lesson:
            #     return student_name, 'Desatualizado', 'Sem Lição', 'AEEEEEE'
        except NoSuchElementException:
            open_situation = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[4]/td/span/label')))
            open_situation.click()
            return student_name, 'Desatualizado', 'Sem Lição'
        
        # Voltando para "Em Aberto"
        open_situation = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="ctl00_ContentPlaceHolder1_tab_tabGrid_rblSituacaoRapido"]/tbody/tr[4]/td/span/label')))
        open_situation.click()
        # print(f'{student_name}: Lição {last_lesson} e proxima será em {next_date}')

        return student_name, last_lesson, next_date
    
    except NoSuchElementException:
        # print('Sem registros')
        return student_name, 'Sem Registros'
    
def check_status(next_date):
    next_date = datetime.strptime(next_date, '%d/%m/%Y').date()
    current_date = date.today()
    start_of_current_week = current_date - timedelta(days=2)

    if next_date > start_of_current_week:
        return 'Atualizado'

    else:
        return 'Desatualizado'
    
#%%
driver = webdriver.Chrome()
driver.get("https://www.sponteweb.com.br/Default.aspx")

wait = WebDriverWait(driver, 10)

#%%
df = pd.DataFrame(columns=['student_id', 'student', 'status', 'last_lesson'])
df

access_interactive(driver)

clear_filters(driver)

students_ids = [2845, 1209, 2882, 3522, 3521, 3663]

for i, student_id in enumerate(students_ids):
    info_students = collect_info(driver, str(student_id))

    if info_students[1] == 'Desatualizado':
        student_name, status, last_lesson = info_students
        df.loc[i] = [student_id, student_name, status, last_lesson]    

    elif info_students[1] == 'Sem Registros':
        student_name, status = info_students
        df.loc[i] = [student_id, student_name, status, 'Sem Lição']

    else:
        student_name, last_lesson, next_date = info_students
        status = check_status(next_date)
        df.loc[i] = [student_id, student_name, status, last_lesson]

df

#%%
# CHEGAGEM COM ALGUNS STUDENTS_IDS
students_ids = [2845, 1209, 2882, 3522, 3521, 3663]

#%%
# CHEGAGEM COM TODOS STUDENTS_IDS
students_ids = [4073,2613,2831,4077,3096,3866,3205,3588,3500,3363,3715,3277,2803,4219,4032,3686,3521,4150,1013,4257,2857,4411,4530,1209,4171,4187,3876,4569,4577,4279,3522,2492,2950,592050294,3186,4535,4289,4222,4591,4321,3367,3863,4382,4276,4037,3400,3082,3688,4313,3115,3798,3384,4196,4415,3288,3157,3881,3614,731,2600,3633,3048,3229,3093,4273,3900,3067,2599,4013,4581,2414,4309,3780,4323,3748,3972,4189,4141,4453,4246,4248,4554,3555,4473,4140,3300,3603,3083,3319,2762,2925,3685,4202,4251,4057,2935,3259,4531,4294,4587,4432,4583,4550,4301,4388,819,3423,3452,4058,3328,1496,4278,2962,264,1824,2666,2689,4118,3094,3483,4167,4438,4047,3014,4584,2883,2611,3967,4525,2232,536,2548,4226,3792,4452,3234,3165,4170,4387,3574,2561,4287,3824,4165,4164,4262,4450,3456,4288,3693,1825,4256,4311,3894,2538,2705,3700,4025,4048,4316,2639,3745,2179,3183,2690,3272,2598,3833,4567,4317,4322,3562,3066,4245,4300,4068,3495,4220,3132,3587,3561,4139,2736,3366,1078,4259,4389,3936,3481,3449,4536,4560,4358,3264,3081,4000]

#%%

df