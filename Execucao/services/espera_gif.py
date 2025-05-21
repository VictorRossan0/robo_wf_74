from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
import logging

def espera_gif_carregamento(driver):
    """
    Aguarda o desaparecimento do gif de carregamento identificado pelo id 'loaderBackGround2'.
    """
    try:
        WebDriverWait(driver, 30).until_not(
            EC.presence_of_element_located((By.XPATH, '//*[@id="loaderBackGround2"]'))
        )
        logging.info("Gif de carregamento concluído")
    except Exception as e:
        logging.warning(f"Timeout ou erro ao esperar o gif de carregamento desaparecer: {e}")

def espera_elemento_selecionavel(xpath, driver):
    """
    Aguarda até que o elemento identificado pelo xpath esteja clicável.

    Parâmetros:
    - xpath (str): XPath do elemento.
    - driver: WebDriver do Selenium.

    Retorno:
    - elemento Selenium WebElement.
    """
    try:
        elemento = WebDriverWait(driver, 30).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        return elemento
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
    except Exception as e:
        logging.error(f"Erro ao remover o overlay: {e}")
