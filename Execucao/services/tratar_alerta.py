import asyncio
import logging
import time

# Sistema de controle global para evitar conflitos
_handler_global_configurado = False
_ultima_configuracao = 0
_alertas_tratados_sessao = []
_page_atual = None

async def tratar_alerta(page):
    """
    Função ULTRA-SIMPLIFICADA para lidar com alertas.
    Evita conflitos usando controle temporal.
    """
    global _handler_global_configurado, _ultima_configuracao, _alertas_tratados_sessao, _page_atual
    
    # Evitar reconfiguração muito frequente (menos de 2 segundos)
    agora = time.time()
    if _handler_global_configurado and (agora - _ultima_configuracao) < 2:
        print("ℹ️ Handler recente, aguardando...")
        await asyncio.sleep(2)
        return
    
    try:
        # Limpar handlers existentes se mudou de página
        if _page_atual != page:
            try:
                if _page_atual:
                    _page_atual.remove_all_listeners("dialog")
                _handler_global_configurado = False
            except:
                pass
        
        _page_atual = page
        
        # Configurar handler único se necessário
        if not _handler_global_configurado:
            
            def handle_alert_simples(dialog):
                try:
                    alert_text = dialog.message
                    _alertas_tratados_sessao.append(alert_text)
                    print(f"🚨 ALERTA: {alert_text}")
                    logging.info(f"Alerta: {alert_text}")
                    
                    # Aceitar imediatamente
                    dialog.accept()
                    print("✅ Aceito")
                    logging.info("Alerta aceito")
                except Exception as e:
                    print(f"⚠️ Erro no handler: {e}")
            
            # Limpar primeiro, depois configurar
            try:
                page.remove_all_listeners("dialog")
            except:
                pass
            
            page.on("dialog", handle_alert_simples)
            _handler_global_configurado = True
            _ultima_configuracao = agora
            print("🔧 Handler único configurado")
        
        # Aguardar alertas
        await asyncio.sleep(3)
        
        # Resultado
        alertas_nesta_chamada = len(_alertas_tratados_sessao)
        if alertas_nesta_chamada > 0:
            print(f"✅ {alertas_nesta_chamada} alerta(s) tratado(s) na sessão")
            logging.info(f"{alertas_nesta_chamada} alerta(s) tratado(s)")
        else:
            print("ℹ️ Nenhum alerta detectado")
            logging.info("Nenhum alerta detectado")

    except Exception as e:
        print(f"❌ Erro no tratamento: {e}")
        logging.error(f"Erro ao tratar alertas: {e}")

def limpar_handlers_alertas(page):
    """
    Força limpeza completa do sistema de alertas.
    """
    global _handler_global_configurado, _alertas_tratados_sessao, _page_atual
    try:
        page.remove_all_listeners("dialog")
        _handler_global_configurado = False
        _alertas_tratados_sessao = []
        _page_atual = None
        print("🧹 Sistema de alertas resetado")
    except Exception as e:
        print(f"⚠️ Erro ao limpar: {e}")

def resetar_sistema_alertas():
    """
    Reset completo para nova execução.
    """
    global _handler_global_configurado, _ultima_configuracao, _alertas_tratados_sessao, _page_atual
    _handler_global_configurado = False
    _ultima_configuracao = 0
    _alertas_tratados_sessao = []
    _page_atual = None
    print("🔄 Sistema de alertas resetado para nova execução")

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
