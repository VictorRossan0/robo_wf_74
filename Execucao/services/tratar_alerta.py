# REMOVIDO - SISTEMA ANTIGO SUBSTITUÍDO PELO DIALOG HANDLER CENTRALIZADO
# Este arquivo foi atualizado para usar o novo sistema centralizado

import asyncio
import logging
from .dialog_handler_centralizado import configurar_dialog_handler, aguardar_dialogs_finalizados

async def tratar_alerta(page):
    """
    FUNÇÃO ATUALIZADA - Usa o novo sistema centralizado de dialog handling
    Evita conflitos entre múltiplos handlers
    """
    try:
        # Configura o handler centralizado único
        await configurar_dialog_handler(page)
        
        # Aguarda um pouco para possíveis diálogos aparecerem
        await asyncio.sleep(0.5)
        
        # Aguarda que qualquer diálogo ativo seja finalizado
        await aguardar_dialogs_finalizados(page, timeout=3)
        
        logging.info("✅ Sistema de alerta centralizado ativo")
        
    except Exception as e:
        logging.error(f"❌ Erro no sistema de alerta centralizado: {e}")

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
            
        print(f"🧹 Handler removido para página {page_id}")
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
