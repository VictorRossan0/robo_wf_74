from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_servico(driver, xpath, servico):
    
    # Lista de serviços disponíveis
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

    # Verifica se o serviço fornecido é válido
    if servico not in servicos_disponiveis:
        print(f"Serviço '{servico}' não é válido.")
        return

    # Obtém o valor correspondente ao serviço fornecido
    descricao_servico = servicos_disponiveis[servico]

    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )

        # Limpa o campo antes de preencher
        campo_input.clear()

        print(f"Preenchendo o campo com o valor: {descricao_servico}")

        # Preenche o campo com o valor mapeado
        campo_input.send_keys(descricao_servico)

        # Pressiona Enter
        campo_input.send_keys(Keys.ENTER)

        print("Campo preenchido com sucesso.")
    except Exception:
        print(f"Erro ao preencher o campo")
