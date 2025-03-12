from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_priorizacao(driver, xpath, priorizacao):
    # Lista de priorizações disponíveis
    priorizacoes_disponiveis = {
        "Normal": "Normal",
        "Atendimento Anatel": "Atendimento Anatel",
        "EILD Normal": "EILD Normal",
        "EILD Especial": "EILD Especial",
        "Interligação": "Interligação",
        "P0": "P0",
        "P-1": "P-1"
    }

    # Verifica se a priorização fornecida é válida
    if priorizacao not in priorizacoes_disponiveis:
        print(f"Prioridade '{priorizacao}' não é válida.")
        return

    # Obtém o valor correspondente à priorização fornecida
    descricao_priorizacao = priorizacoes_disponiveis[priorizacao]

    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )

        # Limpa o campo antes de preencher
        campo_input.clear()

        print(f"Preenchendo o campo com o valor: {descricao_priorizacao}")

        # Preenche o campo com o valor mapeado
        campo_input.send_keys(descricao_priorizacao)

        # Pressiona Enter
        campo_input.send_keys(Keys.ENTER)

        print("Campo preenchido com sucesso.")
    except Exception:
        print(f"Erro ao preencher o campo")
