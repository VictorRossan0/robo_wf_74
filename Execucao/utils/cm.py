from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_cm(driver, xpath, cm):
    # Lista de CMs disponíveis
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

    # Verifica se o CM fornecido é válido
    if cm not in cms_disponiveis:
        print(f"CM '{cm}' não é válido.")
        return

    # Obtém o valor correspondente ao CM fornecido
    descricao_cm = cms_disponiveis[cm]

    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )

        # Limpa o campo antes de preencher
        campo_input.clear()

        print(f"Preenchendo o campo com o valor: {descricao_cm}")

        # Preenche o campo com o valor mapeado
        campo_input.send_keys(descricao_cm)

        # Pressiona Enter
        campo_input.send_keys(Keys.ENTER)

        print("Campo preenchido com sucesso.")
    except Exception:
        print(f"Erro ao preencher o campo")
