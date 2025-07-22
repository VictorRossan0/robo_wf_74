import logging
import asyncio
import os
from Models.resolver_captcha import quebrar_captcha
from Models.baixar_imagem import baixar_imagem

async def preencher_captcha_e_enviar(page, login, senha):
    """
    Realiza o login no sistema, preenchendo login, senha e captcha.
    Retorna True se login for bem-sucedido, False caso contrário.
    """
    logging.info("Abrindo o navegador e acessando a página de login.")
    try:
        await page.goto('https://secure.embratel.com.br/wfep/NovoLogin.aspx')
        await page.wait_for_selector('#Login1', timeout=10000)

        element_login = await page.wait_for_selector('#Login1')
        await element_login.fill(login)

        logging.info("Login preenchido com sucesso.")
        await asyncio.sleep(2)
        
        element_senha = await page.wait_for_selector('#txtSenha')
        await element_senha.fill(senha)
        
        logging.info("Senha preenchida com sucesso.")
        await asyncio.sleep(2)

        elemento_img = await page.wait_for_selector('xpath=//img[contains(@src, "CaptchaImage.aspx")]')
        url_imagem = await elemento_img.get_attribute('src')
        
        # Verificar se a URL é relativa e converter para absoluta
        if not url_imagem.startswith('http'):
            base_url = 'https://secure.embratel.com.br/wfep/'
            url_imagem = base_url + url_imagem
            
        caminho_diretorio_images = 'Images'
        caminho_local_imagem = os.path.join(caminho_diretorio_images, "teste")
        baixar_imagem(url_imagem, caminho_local_imagem)

        texto_captcha = quebrar_captcha()
        element_captcha = await page.wait_for_selector('[name="CaptchaControl1"]')
        element_botao_login = await page.wait_for_selector('[name="btnLogin"]')

        if texto_captcha is not None:
            await element_captcha.fill(texto_captcha)
            await element_botao_login.click()

            # Verificar se há alerta após o envio
            try:
                # Aguarda por alerta por 20 segundos
                page.on("dialog", lambda dialog: asyncio.create_task(handle_dialog(dialog)))
                await page.wait_for_timeout(20000)  # Aguarda 20s para ver se aparece alerta
                
                logging.info("Nenhum alerta detectado. Login realizado com sucesso!")
                await asyncio.sleep(3)
                return True
                
            except Exception as e:
                logging.warning(f"Possível erro no CAPTCHA: {e}")
                return False

        else:
            logging.warning("Aviso: Texto do captcha não foi extraído corretamente.")
            await element_botao_login.click()
            logging.info("Tentativa de login enviada mesmo sem captcha.")
            return False

    except Exception as e:
        logging.error(f"Erro durante o login: {e}")
        return False

async def handle_dialog(dialog):
    """
    Manipula alertas/dialogs que aparecem na página
    """
    alert_text = dialog.message
    logging.warning(f"Alerta detectado: {alert_text}")
    await dialog.accept()  # Fechar o alerta
    logging.info("Erro no CAPTCHA detectado via alerta.")
    return False
