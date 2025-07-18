import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import os
from Models.resolver_captcha import quebrar_captcha
from Models.baixar_imagem import baixar_imagem
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException

edge_driver_path = 'C:/Users/Hitss/robo_wf_74/Drivers/msedgedriver.exe'

def iniciar_driver(edge_driver_path):
    """
    Inicializa o driver do Edge.
    """
    try:
        driver = webdriver.Edge(edge_driver_path)
        logging.info("Driver Edge iniciado com sucesso.")
        return driver
    except Exception:
        logging.exception(f"Erro ao iniciar o driver Edge")
        return None

def preencher_captcha_e_enviar(driver, login, senha):
    """
    Realiza o login no sistema, preenchendo login, senha e captcha.
    Retorna o driver ou None se falhar no CAPTCHA.
    """
    logging.info("Abrindo o navegador e acessando a página de login.")
    try:
        driver.get('https://secure.embratel.com.br/wfep/NovoLogin.aspx')
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, 'Login1')))

        element_login = driver.find_element(By.ID, 'Login1')
        element_login.send_keys(login)

        logging.info("Login preenchido com sucesso.")
        time.sleep(2)
        
        element_senha = driver.find_element(By.ID, 'txtSenha')
        element_senha.send_keys(senha)
        
        logging.info("Senha preenchida com sucesso.")
        time.sleep(2)

        elemento_img = driver.find_element(By.XPATH, '//img[contains(@src, "CaptchaImage.aspx")]')
        url_imagem = elemento_img.get_attribute('src')
        caminho_diretorio_images = 'Images'
        caminho_local_imagem = os.path.join(caminho_diretorio_images, "teste")
        baixar_imagem(url_imagem, caminho_local_imagem)

        texto_captcha = quebrar_captcha()
        element_captcha = driver.find_element(By.NAME, 'CaptchaControl1')
        element_botao_login = driver.find_element(By.NAME, 'btnLogin')

        if texto_captcha is not None:
            element_captcha.send_keys(texto_captcha)
            element_botao_login.click()

            # Verificar se há alerta após o envio
            try:
                alert = WebDriverWait(driver, 20).until(EC.alert_is_present())
                alert_text = alert.text
                logging.warning(f"Alerta detectado: {alert_text}")
                alert.accept()  # Fechar o alerta
                logging.info("Erro no CAPTCHA. Encerrando execução como sucesso.")
                time.sleep(3)
                driver.quit()
                return None  # Encerra o fluxo
            except TimeoutException:
                logging.info("Nenhum alerta detectado. Tentando acessar a próxima etapa...")

            logging.info("Login, senha e captcha enviados com sucesso")
            time.sleep(3)
            return driver
        else:
            logging.warning("Aviso: Texto do captcha não foi extraído corretamente.")
            element_botao_login.click()
            logging.info("Tentativa de login enviada mesmo sem captcha.")
            driver.quit()
            return None  # Encerra o fluxo

    except NoSuchElementException:
        logging.error("Elemento não encontrado")
    except WebDriverException:
        logging.error("Erro no WebDriver")
    except Exception:
        logging.error("Erro inesperado")

    driver.quit()
    return None
