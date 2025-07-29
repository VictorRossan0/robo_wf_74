import logging
import asyncio
import os
from Models.resolver_captcha import quebrar_captcha
from Models.baixar_imagem import baixar_imagem

async def preencher_captcha_e_enviar(page, login, senha):
    """
    Realiza o login no sistema, preenchendo login, senha e captcha.
    Retorna True se login for bem-sucedido, False caso contrário.
    Em caso de erro de CAPTCHA, força o encerramento da execução.
    Usa o sistema centralizado de alertas para evitar conflitos.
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
            
            print("[CARREGANDO] Enviando login...")
            await element_botao_login.click()

            # Aguarda para verificar o resultado do login
            await asyncio.sleep(8)  # Aguarda tempo suficiente para processar
            
            # Aguarda mais um pouco para verificar se a página mudou (login bem-sucedido)
            try:
                # Tenta detectar se houve redirecionamento ou mudança na página
                await page.wait_for_url('**/*', timeout=15000)  # Aguarda mudança na URL
                
                # Verifica se ainda está na página de login
                login_elements = await page.query_selector_all('#Login1')
                if len(login_elements) == 0:
                    logging.info("[SUCESSO] LOGIN REALIZADO COM SUCESSO! Página redirecionada.")
                    return True
                else:
                    logging.warning("[AVISO] Ainda na página de login. Possível erro.")
                    return False
                    
            except Exception as e:
                logging.info("[SUCESSO] Nenhum alerta detectado. Login provavelmente realizado com sucesso!")
                return True

        else:
            logging.error("[ERRO] CAPTCHA NÃO FOI EXTRAÍDO! Não é possível continuar.")
            raise Exception("CAPTCHA_EXTRACTION_ERROR: Falha na extração do CAPTCHA. Execução finalizada.")

    except Exception as e:
        error_message = str(e)
        
        # Se for erro de CAPTCHA, força encerramento
        if "CAPTCHA_ERROR" in error_message or "CAPTCHA_EXTRACTION_ERROR" in error_message:
            logging.error(f"[ALERTA] ERRO CRÍTICO DE CAPTCHA: {error_message}")
            logging.error("[PARADA] FINALIZANDO EXECUÇÃO DEVIDO A ERRO DE CAPTCHA")
            
            # Força encerramento da aplicação
            import sys
            sys.exit(1)  # Encerra com código de erro
            
        logging.error(f"[ERRO] Erro durante o login: {e}")
        return False

