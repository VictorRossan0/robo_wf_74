from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_unidade_negocio(driver, xpath, unidade_negocio):
    # Lista de unidades de negócio disponíveis
    unidade_negocios_disponiveis = {
        "Empresarial": "Empresarial",
        "Pessoal": "Pessoal",
        "TELMEX": "TELMEX"
    }

    # Verifica se a unidade de negócio fornecida é válida
    if unidade_negocio not in unidade_negocios_disponiveis:
        print(f"Unidade de Negócio '{unidade_negocio}' não é válida.")
        return

    # Obtém o valor correspondente à unidade de negócio fornecida
    descricao_unidade = unidade_negocios_disponiveis[unidade_negocio]

    try:
        # Espera até que o campo de entrada esteja clicável
        campo_input = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )

        # Limpa o campo antes de preencher
        campo_input.clear()

        print(f"Preenchendo o campo com o valor: {descricao_unidade}")

        # Preenche o campo com o valor mapeado
        campo_input.send_keys(descricao_unidade)

        # Pressiona Enter
        campo_input.send_keys(Keys.ENTER)

        print("Campo preenchido com sucesso.")
    except Exception:
        print(f"Erro ao preencher o campo")
