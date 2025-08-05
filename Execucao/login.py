import logging
import asyncio
import os
from Config.timeouts import *
from Models.resolver_captcha import quebrar_captcha
from Models.baixar_imagem import baixar_imagem

async def preencher_captcha_e_enviar(page, login, senha):
    """
    Realiza o login no sistema, preenchendo login, senha e captcha.
    Retorna True se login for bem-sucedido, False caso contrário.
    Em caso de erro de CAPTCHA, força o encerramento da execução.
    """
    logging.info("Abrindo o navegador e acessando a página de login.")
    
    # Variável para controlar se houve erro de CAPTCHA
    captcha_error_detected = False
    
    async def handle_dialog_with_error_control(dialog):
        """
        Manipula alertas/dialogs e detecta erros de CAPTCHA
        """
        nonlocal captcha_error_detected
        alert_text = dialog.message.lower()
        
        logging.error(f"[ALERTA] ALERTA DETECTADO: {dialog.message}")
        
        # Verifica se é erro relacionado ao CAPTCHA
        captcha_error_keywords = [
            'captcha', 'código', 'verificação', 'imagem', 'inválido', 
            'incorreto', 'código de segurança', 'texto da imagem'
        ]
        
        if any(keyword in alert_text for keyword in captcha_error_keywords):
            captcha_error_detected = True
            logging.error("[ERRO] ERRO DE CAPTCHA DETECTADO! Finalizando execução...")
        
        try:
            # Verifica se o diálogo ainda está ativo antes de aceitar
            if not dialog.is_closed():  
                await dialog.accept()
                logging.info("Alerta aceito com sucesso")
            else:
                logging.warning("Alerta já foi fechado - ignorando")
        except Exception as e:
            logging.warning(f"Erro ao aceitar alerta (já pode ter sido processado): {e}")
        
        return captcha_error_detected
    
    try:
        await page.goto('https://secure.embratel.com.br/wfep/NovoLogin.aspx')
        await page.wait_for_selector('#Login1', timeout=ELEMENT_TIMEOUT)

        element_login = await page.wait_for_selector('#Login1')
        await element_login.fill(login)

        logging.info("Login preenchido com sucesso.")
        await asyncio.sleep(2)
        
        element_senha = await page.wait_for_selector('#txtSenha')
        await element_senha.fill(senha)
        
        logging.info("Senha preenchida com sucesso.")
        await asyncio.sleep(2)

        elemento_img = await page.wait_for_selector('//img[contains(@src, "CaptchaImage.aspx")]')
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
            logging.info(f"[LOGIN] CAPTCHA extraído: {texto_captcha}")
            await element_captcha.fill(texto_captcha)
            
            # Registra o handler de diálogos ANTES de clicar
            page.on("dialog", handle_dialog_with_error_control)
            
            print("[LOGIN] Enviando login...")
            await element_botao_login.click()

            # Aguarda um tempo para verificar se houve erro
            await asyncio.sleep(5)  # Aguarda 5 segundos para alertas aparecerem
            
            # Verifica se houve erro de CAPTCHA
            if captcha_error_detected:
                logging.error("[ERRO] ERRO DE CAPTCHA CONFIRMADO! Encerrando execução...")
                raise Exception("CAPTCHA_ERROR: Erro no CAPTCHA detectado. Execução finalizada.")
            
            # Aguarda mais um pouco para verificar se a página mudou (login bem-sucedido)
            try:
                # Tenta detectar se houve redirecionamento ou mudança na página
                await page.wait_for_url('**/*', timeout=NAVIGATION_TIMEOUT)  # Aguarda mudança na URL
                
                # Verifica se ainda está na página de login
                login_elements = await page.query_selector_all('#Login1')
                if len(login_elements) == 0:
                    logging.info("[SUCESSO] LOGIN REALIZADO COM SUCESSO! Página redirecionada.")
                    return True
                else:
                    logging.warning("[AVISO] Ainda na página de login. Possível erro.")
                    if captcha_error_detected:
                        raise Exception("CAPTCHA_ERROR: Login falhou - erro de CAPTCHA.")
                    return False
                    
            except Exception as e:
                if captcha_error_detected:
                    logging.error("[ERRO] ERRO DE CAPTCHA DURANTE VERIFICAÇÃO!")
                    raise Exception("CAPTCHA_ERROR: Erro no CAPTCHA detectado durante verificação.")
                
                logging.info("[SUCESSO] Nenhum alerta detectado. Login provavelmente realizado com sucesso!")
                return True

        else:
            logging.error("[ERRO] CAPTCHA NÃO FOI EXTRAÍDO! Não é possível continuar.")
            raise Exception("CAPTCHA_EXTRACTION_ERROR: Falha na extração do CAPTCHA. Execução finalizada.")

    except Exception as e:
        error_message = str(e)
        
        # Se for erro de CAPTCHA, força encerramento
        if "CAPTCHA_ERROR" in error_message or "CAPTCHA_EXTRACTION_ERROR" in error_message:
            # Sanitiza a mensagem de erro para evitar problemas de charset
            safe_error_message = error_message.encode('ascii', 'ignore').decode('ascii')
            logging.error(f"[ALERTA] ERRO CRÍTICO DE CAPTCHA: {safe_error_message}")
            logging.error("[FINALIZANDO] FINALIZANDO EXECUÇÃO DEVIDO A ERRO DE CAPTCHA")
            
            # Força encerramento da aplicação
            import sys
            sys.exit(1)  # Encerra com código de erro
            
        logging.error(f"[ERRO] Erro durante o login: {str(e).encode('ascii', 'ignore').decode('ascii')}")
        return False

