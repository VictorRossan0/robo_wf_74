import asyncio
import logging

async def tratar_alerta(page):
    """
    Função para lidar com alertas presentes na página usando Playwright.

    Parâmetros:
    - page: Page do Playwright.

    Retorno:
    - None
    """
    try:
        # Define um handler para capturar alertas
        alertas_detectados = []
        
        def handle_dialog(dialog):
            alert_text = dialog.message
            alertas_detectados.append(alert_text)
            print(f"Texto do alerta: {alert_text}")
            logging.info(f"Alerta detectado: {alert_text}")
            # Aceita o alerta automaticamente
            asyncio.create_task(dialog.accept())
            print("Alerta aceito")
            logging.info("Alerta aceito")

        # Registra o handler para capturar dialogos
        page.on("dialog", handle_dialog)

        # Aguarda um tempo para permitir que alertas apareçam
        await asyncio.sleep(2)

        # Se alertas foram detectados, aguarda um pouco mais para garantir que foram tratados
        if alertas_detectados:
            await asyncio.sleep(1)
            print(f"Total de {len(alertas_detectados)} alerta(s) tratado(s)")
            logging.info(f"Total de {len(alertas_detectados)} alerta(s) tratado(s)")
        else:
            print("Nenhum alerta detectado.")
            logging.info("Nenhum alerta detectado.")

        # Remove o handler após o tratamento
        page.remove_listener("dialog", handle_dialog)

    except Exception as e:
        print(f"Erro ao tratar alertas: {e}")
        logging.error(f"Erro ao tratar alertas: {e}")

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
