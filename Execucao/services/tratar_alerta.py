from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

def tratar_alerta(driver):
    """
    Função para lidar com alertas presentes na página.

    Parâmetros:
    - driver: WebDriver do Selenium.

    Retorno:
    - None
    """
    while True:
        try:
            # Aguarda até que um alerta esteja presente
            alert = WebDriverWait(driver, 15).until(EC.alert_is_present())

            # Exibe o texto do alerta
            alert_text = alert.text
            print(f"Texto do alerta: {alert_text}")

            # Aceita o alerta
            alert.accept()
            print("Alerta aceito")

        except TimeoutException:
            # Não há mais alertas presentes, sai do loop
            print("Nenhum alerta adicional detectado.")
            break
