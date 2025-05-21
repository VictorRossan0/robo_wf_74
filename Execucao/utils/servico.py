import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_servico(driver, xpath, servico):
    """
    Seleciona um serviço em um campo de formulário via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - xpath (str): XPath do campo de serviço.
    - servico (str): Serviço a ser selecionado.

    Retorno:
    - True se o serviço foi selecionado com sucesso, False caso contrário.
    """
    servicos_disponiveis = {
        "300": "300",
        "800": "800",
        "Backbone": "Backbone",
        "BACKUP 3G": "BACKUP 3G",
        "BLD": "BLD",
        "Business Link Flex": "Business Link Flex",
        "Canal de Voz": "Canal de Voz",
        "Customizado": "Customizado",
        "Datasat Plus": "Datasat Plus",
        "Digidial": "Digidial",
        "Fastnet": "Fastnet",
        "INFOSAT Prime - Banda C": "INFOSAT Prime - Banda C",
        "INFOSAT Prime - Banda KA": "INFOSAT Prime - Banda KA",
        "INFOSAT Prime - Banda KU": "INFOSAT Prime - Banda KU",
        "Intranet": "Intranet",
        "IPSAT - Banda KA": "IPSAT - Banda KA",
        "IPSAT - Banda KU": "IPSAT - Banda KU",
        "MPLS": "MPLS",
        "PME ADE": "PME ADE",
        "Primelink": "Primelink",
        "Realidade IP": "Realidade IP",
        "Rede VIP": "Rede VIP",
        "Renpac": "Renpac",
        "Transmux": "Transmux",
        "VIP Único": "VIP Único",
        "VIPLINE": "VIPLINE",
        "VIPLINE+VIPNET": "VIPLINE+VIPNET",
        "VIPPHONE": "VIPPHONE",
        "VPE - PABX Virtual - Voz": "VPE - PABX Virtual - Voz"
    }

    if servico not in servicos_disponiveis:
        logging.error(f"Serviço '{servico}' não é válido.")
        return False

    descricao_servico = servicos_disponiveis[servico]

    try:
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_servico}")
        campo_input.send_keys(descricao_servico)
        campo_input.send_keys(Keys.ENTER)
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception as e:
        logging.exception(f"Erro ao preencher o campo para serviço '{servico}': {e}")
        return False
