import os
import json
from selenium import webdriver
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service
from Execucao.limpeza import limpar_diretorio, limpar_pycache
from Execucao.login import preencher_captcha_e_enviar
from dotenv import load_dotenv
from Execucao.services.espera_gif import espera_elemento_selecionavel

# Load environment variables from the .env file (if present)
load_dotenv()

def configurar_opcoes_edge():
    options = webdriver.EdgeOptions()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')  
    options.add_argument('--no-sandbox')
    # options.add_argument('--start-maximized')
    return options

def iniciar_driver():
    caminho_driver_edge = os.getenv('CAMINHO_DRIVER_EDGE')
    edge_service = Service(caminho_driver_edge)
    edge_options = configurar_opcoes_edge()
    return webdriver.Edge(service=edge_service, options=edge_options)

def extrair_cidades_para_json(driver, uf, nome_uf):
    try:
        print(f"Iniciando consulta para {nome_uf}")  # Informa que a consulta está começando
        
        # Aguarda e clica no elemento de consulta
        elemento_consulta = espera_elemento_selecionavel('//*[@id="NavigationMenu"]/ul/li[4]/a', driver)
        elemento_consulta.click()
        print("Click em Cliente")
        
        # Aguarda o carregamento da página de consulta
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//*[@id="Form1"]'))
        )
        print("Página de consulta carregada com sucesso")
        
        # Aguarda o dropdown de regional
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.ID, 'MainContent_ddlBuscaUF'))
        )

        print("Dropdown carregado com sucesso")
        
        # Aguarda pela opção "Selecione" ser carregada
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//option[@value='0' and text()='Selecione']"))
        )
        
        print("Opção 'Selecione' carregado com sucesso")
        
        # Clique na área visível do Select2
        select2_container = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.ID, 'select2-MainContent_ddlBuscaUF-container'))
        )
        select2_container.click()
        print("Clique na área do Select2 para UF")

        # Aguarda as opções do Select2 serem carregadas
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, f"//li[text()='{nome_uf}']"))
        )

        # Clica na opção desejada
        option = driver.find_element(By.XPATH, f"//li[text()='{nome_uf}']")
        option.click()
        print(f"Selecionado {nome_uf}")

        # Espera até que o dropdown de cidades seja atualizado
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, "//select[@id='MainContent_ddlBuscaCidade']"))
        )
        
        # Criar diretório para salvar arquivos JSON, se não existir
        output_dir = 'data/cidades'
        os.makedirs(output_dir, exist_ok=True)  # Cria o diretório se não existir
        
        # Extrair todas as opções do dropdown de cidades
        select_cidade = Select(driver.find_element(By.ID, 'MainContent_ddlBuscaCidade'))
        cidades = {
            option.text: option.get_attribute('value')
            for option in select_cidade.options
            if option.text != "Selecione"  # Ignora a opção "Selecione"
        }
        
        # Salvando as cidades em um arquivo JSON
        with open(f'{output_dir}/cidades_{nome_uf}.json', 'w', encoding='utf-8') as f:
            json.dump(cidades, f, ensure_ascii=False, indent=4)

        print(f"Cidades de {nome_uf} extraídas e salvas em '{output_dir}/cidades_{nome_uf}.json' com sucesso.")

    except Exception as e:
        print(f"Erro ao extrair cidades de {nome_uf}: {e}")

def main():
    # Inicializa o driver uma vez
    driver = iniciar_driver()

    # Limpa o cache e diretórios necessários
    limpar_pycache()
    limpar_diretorio('Images')

    # Faz login
    driver = preencher_captcha_e_enviar(driver, os.getenv('LOGIN_WF'), os.getenv('SENHA_WF'))

    # Dicionário com as UFs e seus respectivos valores
    ufs = {
        '5': 'AC',
        '6': 'AL',
        '8': 'AM',
        '7': 'AP',
        '9': 'BA',
        '10': 'CE',
        '11': 'DF',
        '12': 'ES',
        '13': 'GO',
        '14': 'MA',
        '17': 'MG',
        '16': 'MS',
        '15': 'MT',
        '18': 'PA',
        '19': 'PB',
        '21': 'PE',
        '22': 'PI',
        '20': 'PR',
        '23': 'RJ',
        '24': 'RN',
        '26': 'RO',
        '27': 'RR',
        '25': 'RS',
        '28': 'SC',
        '30': 'SE',
        '29': 'SP',
        '31': 'TO',
    }

    for uf, nome_uf in ufs.items():
        extrair_cidades_para_json(driver, uf, nome_uf)

    # Fecha o navegador após todas as extrações
    driver.quit()

if __name__ == '__main__':
    main()
