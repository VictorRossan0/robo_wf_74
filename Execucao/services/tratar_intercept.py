from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException

def tratar_interceptacao_de_clique(driver, elemento):
    """
    Função para lidar com a interceptação de cliques em elementos.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - elemento: localizador do elemento (ex: (By.XPATH, '...')).

    Retorno:
    - None
    """
    while True:
        try:
            # Aguarde até que o elemento esteja clicável
            elemento_clicavel = WebDriverWait(driver, 20).until(
                EC.element_to_be_clickable(elemento))

            # Clique no elemento
            elemento_clicavel.click()
            print("Clicou no elemento")

            # Se clicou com sucesso, saia do loop
            break

        except ElementClickInterceptedException:
            # Outro elemento interceptou o clique, tente novamente
            print("Elemento de clique interceptado. Tentando novamente...")
            continue