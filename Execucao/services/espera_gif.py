from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

def espera_gif_carregamento(driver):
    WebDriverWait(driver, 20).until_not(
        EC.presence_of_element_located(
            (By.XPATH, '//*[@id="loaderBackGround2"]')))
    print("Gif de carregamento concluído")

def espera_elemento_selecionavel(xpath, driver):
    elemento = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.XPATH, xpath)))
    return elemento

def remover_overlay_js(driver):
    """
    Função para remover overlays via JavaScript.
    Remove o elemento com a classe 'v-overlay--active', caso ele esteja presente na página.
    """
    try:
        # Executa um script JavaScript para encontrar e ocultar o overlay
        driver.execute_script("""
            var overlay = document.querySelector('.v-overlay--active');
            if (overlay) {
                overlay.style.display = 'none';  // Faz o overlay desaparecer
                overlay.classList.remove('v-overlay--active');  // Remove a classe ativa (opcional)
            }
        """)
        print("Overlay removido via JavaScript.")
    except Exception as e:
        print(f"Erro ao remover o overlay: {e}")
