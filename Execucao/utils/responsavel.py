from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_responsavel(driver, xpath, responsavel):
    # Lista de responsáveis disponíveis
    responsaveis_disponiveis = {
        "Agendamento": "Agendamento",
        "Coordenação": "Coordenação",
        "Outros": "Outros"
    }
    
    # Verifica se o responsável fornecido é válido
    if responsavel not in responsaveis_disponiveis:
        print(f"Responsável '{responsavel}' não é válido.")
        return

    # Obtém o valor correspondente ao responsável fornecido
    descricao_responsavel = responsaveis_disponiveis[responsavel]

    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )

        # Limpa o campo antes de preencher
        campo_input.clear()

        print(f"Preenchendo o campo com o valor: {descricao_responsavel}")

        # Preenche o campo com o valor mapeado
        campo_input.send_keys(descricao_responsavel)

        # Pressiona Enter
        campo_input.send_keys(Keys.ENTER)

        print("Campo preenchido com sucesso.")
    except Exception:
        print(f"Erro ao preencher o campo")
