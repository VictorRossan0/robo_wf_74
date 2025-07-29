import asyncio
import logging
import time

# Sistema de controle global ULTRA-ROBUSTO
_handler_ativo = False
_dialog_handlers = {}  # Rastreia handlers por página
_lock = asyncio.Lock()  # Previne race conditions

async def tratar_alerta(page):
    """
    Sistema ULTRA-ROBUSTO que ELIMINA completamente erros de double-handling.
    Usa locks async e controle de estado por página.
    """
    global _handler_ativo, _dialog_handlers, _lock
    
    page_id = id(page)  # ID único da página
    
    async with _lock:  # Bloqueia acesso concorrente
        try:
            # Verificar se já existe handler para esta página
            if page_id in _dialog_handlers:
                print("[INFO] Handler já configurado para esta página")
                await asyncio.sleep(1)  # Aguarda processar alertas pendentes
                return
            
            # Configurar handler ÚNICO por página
            print("[CONFIG] Configurando handler único...")
            
            # Remover todos os listeners existentes primeiro
            try:
                page.remove_all_listeners("dialog")
            except:
                pass
            
            # Controle de estado do diálogo
            dialog_being_handled = {'value': False}
            
            async def handle_dialog_once(dialog):
                """Handler que só aceita diálogos uma vez"""
                if dialog_being_handled['value']:
                    return  # Já está sendo tratado
                
                dialog_being_handled['value'] = True
                try:
                    alert_text = dialog.message
                    print(f"[ALERTA] ALERTA: {alert_text}")
                    logging.info(f"Alerta detectado: {alert_text}")
                    
                    # Verificar se é erro de CAPTCHA e tratá-lo adequadamente
                    captcha_keywords = [
                        'captcha', 'código', 'verificação', 'imagem', 'inválido', 
                        'incorreto', 'código de segurança', 'texto da imagem'
                    ]
                    
                    if any(keyword in alert_text.lower() for keyword in captcha_keywords):
                        print(f"[CAPTCHA] ERRO DE CAPTCHA DETECTADO: {alert_text}")
                        logging.error(f"CAPTCHA_ERROR: {alert_text}")
                        # Aceitar o diálogo antes de lançar exceção
                        await dialog.accept()
                        raise Exception(f"CAPTCHA_ERROR: {alert_text}")
                    
                    # Tentar aceitar apenas uma vez para alertas normais
                    await dialog.accept()
                    print("[SUCESSO] Alerta aceito com sucesso")
                    logging.info("Alerta aceito")
                    
                except Exception as e:
                    if "already handled" in str(e):
                        print("[INFO] Diálogo já processado (ignorado)")
                    else:
                        print(f"[AVISO] Erro ao processar diálogo: {e}")
                finally:
                    dialog_being_handled['value'] = False
            
            # Registrar handler único
            page.on("dialog", handle_dialog_once)
            _dialog_handlers[page_id] = True
            _handler_ativo = True
            
            print("[SUCESSO] Handler único registrado com sucesso")
            
        except Exception as e:
            print(f"[ERRO] Erro ao configurar handler: {e}")
            logging.error(f"Erro no handler: {e}")
    
    # Aguardar fora do lock
    await asyncio.sleep(2)  # Tempo para processar alertas

def limpar_handlers_alertas(page):
    """
    Limpeza específica por página
    """
    global _dialog_handlers, _handler_ativo
    
    page_id = id(page)
    try:
        page.remove_all_listeners("dialog")
        if page_id in _dialog_handlers:
            del _dialog_handlers[page_id]
        
        # Se não há mais handlers, desativa global
        if not _dialog_handlers:
            _handler_ativo = False
            
        print(f"[LIMPEZA] Handler removido para página {page_id}")
    except Exception as e:
        print(f"[AVISO] Erro ao limpar handler: {e}")

def resetar_sistema_alertas():
    """
    Reset COMPLETO do sistema
    """
    global _handler_ativo, _dialog_handlers
    _handler_ativo = False
    _dialog_handlers = {}
    print("[RESET] Sistema de alertas COMPLETAMENTE resetado")
    _ultima_configuracao = 0
    _alertas_tratados_sessao = []
    _page_atual = None
    print("[RESET] Sistema de alertas resetado para nova execução")

async def tratar_alerta_com_timeout(page, timeout_seconds=30):
    """
    Versão alternativa que aguarda por alertas por um tempo específico.

    Parâmetros:
    - page: Page do Playwright.
    - timeout_seconds: Tempo limite para aguardar alertas (padrão: 30 segundos).

    Retorno:
    - None
    """
    try:
        alertas_tratados = 0
        timeout_reached = False

        def handle_dialog(dialog):
            nonlocal alertas_tratados
            alert_text = dialog.message
            alertas_tratados += 1
            print(f"Alerta {alertas_tratados}: {alert_text}")
            logging.info(f"Alerta {alertas_tratados}: {alert_text}")
            asyncio.create_task(dialog.accept())
            print(f"Alerta {alertas_tratados} aceito")

        # Registra o handler
        page.on("dialog", handle_dialog)

        # Aguarda por alertas até o timeout
        start_time = asyncio.get_event_loop().time()
        while not timeout_reached:
            current_time = asyncio.get_event_loop().time()
            elapsed_time = current_time - start_time
            
            if elapsed_time >= timeout_seconds:
                timeout_reached = True
                break
                
            await asyncio.sleep(0.5)

        # Remove o handler
        page.remove_listener("dialog", handle_dialog)

        if alertas_tratados > 0:
            print(f"Total de {alertas_tratados} alerta(s) tratado(s)")
            logging.info(f"Total de {alertas_tratados} alerta(s) tratado(s)")
        else:
            print("Nenhum alerta detectado no período.")
            logging.info("Nenhum alerta detectado no período.")

    except Exception as e:
        print(f"Erro ao tratar alertas: {e}")
        logging.error(f"Erro ao tratar alertas: {e}")

async def aguardar_e_tratar_alerta_unico(page, timeout_seconds=10):
    """
    Aguarda por um único alerta e o trata.

    Parâmetros:
    - page: Page do Playwright.
    - timeout_seconds: Tempo limite para aguardar o alerta (padrão: 10 segundos).

    Retorno:
    - str: Texto do alerta se encontrado, None caso contrário.
    """
    try:
        alerta_texto = None
        alerta_encontrado = False

        def handle_dialog(dialog):
            nonlocal alerta_texto, alerta_encontrado
            alerta_texto = dialog.message
            alerta_encontrado = True
            print(f"Alerta único detectado: {alerta_texto}")
            logging.info(f"Alerta único detectado: {alerta_texto}")
            asyncio.create_task(dialog.accept())
            print("Alerta único aceito")

        # Registra o handler
        page.on("dialog", handle_dialog)

        # Aguarda até encontrar um alerta ou timeout
        start_time = asyncio.get_event_loop().time()
        while not alerta_encontrado:
            current_time = asyncio.get_event_loop().time()
            elapsed_time = current_time - start_time
            
            if elapsed_time >= timeout_seconds:
                break
                
            await asyncio.sleep(0.1)

        # Remove o handler
        page.remove_listener("dialog", handle_dialog)

        if not alerta_encontrado:
            print("Nenhum alerta detectado no tempo limite.")
            logging.info("Nenhum alerta detectado no tempo limite.")

        return alerta_texto

    except Exception as e:
        print(f"Erro ao aguardar alerta único: {e}")
        logging.error(f"Erro ao aguardar alerta único: {e}")
        return None
