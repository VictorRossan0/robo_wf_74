from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

def tratar_alerta(driver):
    """
    Função para lidar com alertas presentes na página.
    """
    while True:
        try:
            # Aguarde até que um alerta esteja presente
            alert = WebDriverWait(driver, 30).until(EC.alert_is_present())

            # Verifique o texto do alerta
            alert_text = alert.text.lower()
            print(f"Texto do alerta: {alert_text}")

            # Decida como lidar com o alerta
            alert.accept()  # Aceita o alerta
            print("Alerta aceito")

        except TimeoutException:
            # Não há mais alertas presentes, saia do loop
            print("Nenhum alerta adicional detectado.")
            break
