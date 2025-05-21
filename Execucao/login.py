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
    except Exception as e:
        logging.exception(f"Erro ao iniciar o driver Edge: {e}")
        return None

def preencher_captcha_e_enviar(driver, login, senha):
    """
    Realiza o login no sistema, preenchendo login, senha e captcha.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - login (str): Usuário.
    - senha (str): Senha.

    Retorna:
    - driver: WebDriver após tentativa de login.
    """
    logging.info("Abrindo o navegador e acessando a página de login.")
    try:
        driver.get('https://secure.embratel.com.br/wfep/NovoLogin.aspx')
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, 'Login1')))

        # Preencher login e senha
        element_login = driver.find_element(By.ID, 'Login1')
        element_login.send_keys(login)

        element_senha = driver.find_element(By.ID, 'txtSenha')
        element_senha.send_keys(senha)

        # Encontrar o elemento da imagem do captcha
        elemento_img = driver.find_element(By.XPATH, '//img[contains(@src, "CaptchaImage.aspx")]')
        url_imagem = elemento_img.get_attribute('src')
        caminho_diretorio_images = 'Images'
        caminho_local_imagem = os.path.join(caminho_diretorio_images, "teste")
        
        # Baixar e salvar a imagem do captcha
        baixar_imagem(url_imagem, caminho_local_imagem)

        # Quebrar o captcha
        texto_captcha = quebrar_captcha()

        # Preencher o campo do captcha
        element_captcha = driver.find_element(By.NAME, 'CaptchaControl1')

        # Encontrar o botão de login
        element_botao_login = driver.find_element(By.NAME, 'btnLogin')

        # Verificar se o texto_captcha não é None antes de enviar para o campo
        if texto_captcha is not None:
            element_captcha.send_keys(texto_captcha)
            element_botao_login.click()

            # Verificar se há alerta após o envio
            try:
                alert = WebDriverWait(driver, 20).until(EC.alert_is_present())
                alert_text = alert.text
                print(f"Alerta detectado: {alert_text}")
                alert.accept()  # Fechar o alerta
                return preencher_captcha_e_enviar(driver, login, senha)  # Tentar novamente
            except TimeoutException:
                print("Nenhum alerta detectado. Tentando acessar a próxima etapa...")

            print("Login, senha e captcha enviados com sucesso")
            time.sleep(3)
            return driver
        else:
            print("Aviso: Texto do captcha não foi extraído corretamente.")
            element_botao_login.click()
            print("Tentativa de login enviada mesmo sem captcha.")

    except NoSuchElementException as e:
        print(f"Elemento não encontrado: {e}")
    except WebDriverException as e:
        print(f"Erro no WebDriver: {e}")
    except Exception as e:
        print(f"Erro inesperado: {e}")

    return driver
