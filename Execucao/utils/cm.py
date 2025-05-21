import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_cm(driver, xpath, cm):
    """
    Seleciona um CM em um campo de formulário via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - xpath (str): XPath do campo de CM.
    - cm (str): Código do CM a ser selecionado.

    Retorno:
    - True se o CM foi selecionado com sucesso, False caso contrário.
    """
    cms_disponiveis = {
        "BNU": "BNU",
        "CCO": "CCO",
        "CSL": "CSL",
        "CTA": "CTA",
        "CUA": "CUA",
        "FNS": "FNS",
        "IAI": "IAI",
        "JCA": "JCA",
        "JVE": "JVE",
        "LGS": "LGS",
        "NHO": "NHO",
        "PAE": "PAE",
        "PAS": "PAS",
        "PLT": "PLT",
        "SAN": "SAN",
        "SCR": "SCR",
        "SMA": "SMA",
        "UGN": "UGN",
        "BRU": "BRU",
        "CAS": "CAS",
        "OCO": "OCO",
        "PPE": "PPE",
        "RPO": "RPO",
        "SJC": "SJC",
        "SOC": "SOC",
        "SPO": "SPO",
        "SRR": "SRR",
        "STS": "STS",
        "SNE": "SNE",
        "BHE": "BHE",
        "GVS": "GVS",
        "JFA": "JFA",
        "MCL": "MCL",
        "ULA": "ULA",
        "VGA": "VGA",
        "CGE": "CGE",
        "CSC": "CSC",
        "FOZ": "FOZ",
        "LDA": "LDA",
        "MGA": "MGA",
        "PGO": "PGO",
        "PNG": "PNG",
        "CPS": "CPS",
        "RJO": "RJO",
        "VRD": "VRD",
        "VTA": "VTA",
        "CIM": "CIM",
        "CNA": "CNA",
        "SMT": "SMT",
        "BSA": "BSA",
        "VCA": "VCA",
        "FSA": "FSA",
        "ILH": "ILH",
        "SDR": "SDR",
        "AJU": "AJU",
        "MCO": "MCO",
        "FLA": "FLA",
        "JNE": "JNE",
        "JPA": "JPA",
        "RCE": "RCE",
        "TSA": "TSA",
        "MRO": "MRO",
        "NTL": "NTL",
        "BAG": "BAG",
        "BES": "BES",
        "BLM": "BLM",
        "BVA": "BVA",
        "CBA": "CBA",
        "CPE": "CPE",
        "CWL": "CWL",
        "GNA": "GNA",
        "ITZ": "ITZ",
        "JIP": "JIP",
        "MNS": "MNS",
        "PMJ": "PMJ",
        "PVO": "PVO",
        "RBO": "RBO",
        "ROI": "ROI",
        "SLS": "SLS",
        "SNO": "SNO",
        "MBA": "MBA",
        "SRM": "SRM",
        "MPA": "MPA",
        "ATM": "ATM",
        "RDO": "RDO",
        "DOS": "DOS",
        "ANS": "ANS",
        "RVD": "RVD"
    }

    if cm not in cms_disponiveis:
        logging.error(f"CM '{cm}' não é válido.")
        return False

    descricao_cm = cms_disponiveis[cm]

    try:
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_cm}")
        campo_input.send_keys(descricao_cm)
        campo_input.send_keys(Keys.ENTER)
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception as e:
        logging.exception(f"Erro ao preencher o campo para CM '{cm}': {e}")
        return False
