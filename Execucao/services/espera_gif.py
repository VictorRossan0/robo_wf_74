from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
import logging

def espera_gif_carregamento(driver, timeout=60):
    """
    Aguarda o desaparecimento do gif de carregamento identificado pelo id 'loaderBackGround2'.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - timeout (int): Tempo máximo de espera em segundos. Padrão é 60 segundos.

    """
    try:
        WebDriverWait(driver, timeout).until_not(
            EC.presence_of_element_located((By.XPATH, '//*[@id="loaderBackGround2"]'))
        )
        logging.info("Gif de carregamento concluído")
    except TimeoutException:
        logging.warning("Timeout ao esperar o gif de carregamento desaparecer")
    except Exception as e:
        logging.warning(f"Erro ao esperar o gif de carregamento desaparecer: {e}")

def espera_elemento_selecionavel(xpath, driver, timeout=60):
    """
    Aguarda até que o elemento identificado pelo xpath esteja clicável.

    Parâmetros:
    - xpath (str): XPath do elemento.
    - driver: WebDriver do Selenium.
    - timeout (int): Tempo máximo de espera em segundos. Padrão é 60 segundos.

    Retorno:
    - elemento Selenium WebElement.
    """
    try:
        elemento = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        return elemento
    except TimeoutException:
        logging.error(f"Timeout ao esperar elemento selecionável ({xpath})")
    except Exception as e:
        logging.error(f"Erro ao esperar elemento selecionável ({xpath}): {e}")
    return None

def remover_overlay_js(driver):
    """
    Remove overlays via JavaScript.
    Remove o elemento com a classe 'v-overlay--active', caso ele esteja presente na página.
    """
    try:
        driver.execute_script("""
            var overlay = document.querySelector('.v-overlay--active');
            if (overlay) {
                overlay.style.display = 'none';
                overlay.classList.remove('v-overlay--active');
            }
        """)
        logging.info("Overlay removido via JavaScript.")
        return True
    except Exception as e:
        logging.error(f"Erro ao remover o overlay: {e}")
        return False
