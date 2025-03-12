from Execucao.services.convert_M_for_G import converter_para_G
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def processar_velocidade(velocidade_planilha):
    """
    Processa a velocidade fornecida e retorna seu valor em formato padrão.
    
    Args:
        velocidade_planilha (str): A velocidade a ser processada.

    Returns:
        str: A velocidade formatada ou None se não reconhecida.
    """
    lista_velocidade = [
        '2,4K', '8K', '9,6K', '19,2K', '64K', '128K', '256K', '512K',
        '768K', '1024K', '1536K', '1984K', '2M', '2560K', '3M', '4M', '5M',
        '6M', '7M', '8M', '9M', '10M', '11M', '12M', '13M', '14M', '15M',
        '16M', '18M', '20M', '21M', '22M', '24M', '25M', '26M', '28M',
        '30M', '31M', '32M', '34M', '36M', '38M', '40M', '42M', '45M',
        '46M', '48M', '50M', '54M', '56M', '58M', '60M', '64M', '66M',
        '68M', '70M', '74M', '75M', '80M', '84M', '90M', '96M', '100M',
        '150M', '155M', '200M', '210M', '300M', '400M', '500M', '600M',
        '700M', '800M', '900M'
    ]
    lista_velocidade_giga = [
        '1000M', '2000M', '3000M', '4000M', '5000M', '6000M', '7000M',
        '8000M', '9000M', '10000M'
    ]
    
    # Se velocidade_planilha for None, retorna '2M'
    if velocidade_planilha is None:
        return '2M'

    # Tratamento específico para 'UNICA'
    if velocidade_planilha.upper() == 'UNICA' or velocidade_planilha == 'None' or velocidade_planilha == 'UNICA - Não':
        return '2M'
    elif velocidade_planilha.upper() == '3OM':
        return '30M'
    
    # Substitui ',' por '.' e retorna em Giga se necessário
    if velocidade_planilha in lista_velocidade:
        return velocidade_planilha.replace(',', '.')
    elif velocidade_planilha in lista_velocidade_giga:
        return converter_para_G(velocidade_planilha)
    else:
        print(f"Velocidade '{velocidade_planilha}' não reconhecida.")
        return None

def selecionar_velocidade(driver, xpath, velocidade):
    # Lista de velocidades disponíveis
    velocidades_disponiveis = {
        "2,4K": "2,4K",
        "8K": "8K",
        "9,6K": "9,6K",
        "19,2K": "19,2K",
        "64K": "64K",
        "128K": "128K",
        "256K": "256K",
        "512K": "512K",
        "768K": "768K",
        "1024K": "1024K",
        "1536K": "1536K",
        "1984K": "1984K",
        "2M": "2M",
        "2560K": "2560K",
        "3M": "3M",
        "4M": "4M",
        "5M": "5M",
        "6M": "6M",
        "7M": "7M",
        "8M": "8M",
        "9M": "9M",
        "10M": "10M",
        "11M": "11M",
        "12M": "12M",
        "13M": "13M",
        "14M": "14M",
        "15M": "15M",
        "16M": "16M",
        "18M": "18M",
        "20M": "20M",
        "21M": "21M",
        "22M": "22M",
        "24M": "24M",
        "25M": "25M",
        "26M": "26M",
        "28M": "28M",
        "30M": "30M",
        "31M": "31M",
        "32M": "32M",
        "34M": "34M",
        "36M": "36M",
        "38M": "38M",
        "40M": "40M",
        "42M": "42M",
        "45M": "45M",
        "46M": "46M",
        "48M": "48M",
        "50M": "50M",
        "54M": "54M",
        "56M": "56M",
        "58M": "58M",
        "60M": "60M",
        "64M": "64M",
        "66M": "66M",
        "68M": "68M",
        "70M": "70M",
        "74M": "74M",
        "75M": "75M",
        "80M": "80M",
        "84M": "84M",
        "90M": "90M",
        "96M": "96M",
        "100M": "100M",
        "150M": "150M",
        "155M": "155M",
        "200M": "200M",
        "210M": "210M",
        "300M": "300M",
        "400M": "400M",
        "500M": "500M",
        "600M": "600M",
        "700M": "700M",
        "800M": "800M",
        "900M": "900M",
        "1G": "1G",
        "2G": "2G",
        "3G": "3G",
        "4G": "4G",
        "5G": "5G",
        "6G": "6G",
        "7G": "7G",
        "8G": "8G",
        "10G": "10G",
        "50G": "50G",
        "100G": "100G",
        "UNICA": "2M"
    }

    # Verifica se a velocidade fornecida é válida
    if velocidade not in velocidades_disponiveis:
        print(f"Velocidade '{velocidade}' não é válida.")
        return

    # Obtém o valor correspondente à velocidade fornecida
    descricao_velocidade = velocidades_disponiveis[velocidade]

    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )

        # Limpa o campo antes de preencher
        campo_input.clear()

        print(f"Preenchendo o campo com o valor: {descricao_velocidade}")

        # Preenche o campo com o valor mapeado
        campo_input.send_keys(descricao_velocidade)

        # Pressiona Enter
        campo_input.send_keys(Keys.ENTER)

        print("Campo preenchido com sucesso.")
    except Exception:
        print(f"Erro ao preencher o campo")
