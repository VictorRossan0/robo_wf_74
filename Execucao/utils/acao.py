from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_acao(driver, xpath, acao):
    # Lista de ações disponíveis (para referência)
    acoes_disponiveis = {
        "Alterar": "Alterar",
        "Ativar": "Ativar",
        "Desativar": "Desativar",
        "Migrar": "Migrar"
    }

    # Verifica se a ação fornecida é válida
    if acao not in acoes_disponiveis:
        print(f"Ação '{acao}' não é válida.")
        return

    # Obtém o valor correspondente à ação fornecida
    descricao_acao = acoes_disponiveis[acao]

    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )

        # Limpa o campo antes de preencher
        campo_input.clear()

        print(f"Preenchendo o campo com o valor: {descricao_acao}")

        # Preenche o campo com o valor mapeado
        campo_input.send_keys(descricao_acao)

        # Pressiona Enter
        campo_input.send_keys(Keys.ENTER)

        print("Campo preenchido com sucesso.")
    except Exception:
        print(f"Erro ao preencher o campo")
