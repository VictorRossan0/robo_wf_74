import asyncio
import logging

async def tratar_interceptacao_de_clique(page, selector, timeout=20, max_attempts=5):
    """
    Função para lidar com a interceptação de cliques em elementos usando Playwright.

    Parâmetros:
    - page: Page do Playwright.
    - selector (str): Seletor do elemento (CSS ou xpath=...).
    - timeout (int): Tempo máximo de espera por tentativa em segundos. Padrão é 20 segundos.
    - max_attempts (int): Número máximo de tentativas. Padrão é 5.

    Retorno:
    - bool: True se clique foi bem-sucedido, False caso contrário.
    """
    for attempt in range(max_attempts):
        try:
            # Aguarda até que o elemento esteja visível e clicável
            elemento = await page.wait_for_selector(selector, state='visible', timeout=timeout * 1000)
            
            if elemento and await elemento.is_enabled():
                # Tenta clicar no elemento
                await elemento.click()
                print(f"Clicou no elemento com sucesso (tentativa {attempt + 1})")
                logging.info(f"Clique bem-sucedido no elemento: {selector}")
                return True
            else:
                print(f"Elemento não está habilitado (tentativa {attempt + 1})")
                await asyncio.sleep(1)
                continue

        except Exception as e:
            print(f"Interceptação ou erro no clique (tentativa {attempt + 1}/{max_attempts}): {e}")
            logging.warning(f"Erro ao clicar no elemento {selector}: {e}")
            
            # Aguarda um pouco antes de tentar novamente
            await asyncio.sleep(1)
            
            # Se não for a última tentativa, continua
            if attempt < max_attempts - 1:
                continue
            else:
                print(f"Falha ao clicar após {max_attempts} tentativas")
                logging.error(f"Falha ao clicar no elemento {selector} após {max_attempts} tentativas")
                return False

    return False

async def clicar_com_retry(page, selector, timeout=20, max_attempts=3):
    """
    Versão simplificada que tenta clicar em um elemento com retry.

    Parâmetros:
    - page: Page do Playwright.
    - selector (str): Seletor do elemento (CSS ou xpath=...).
    - timeout (int): Tempo máximo de espera por tentativa em segundos.
    - max_attempts (int): Número máximo de tentativas.

    Retorno:
    - bool: True se clique foi bem-sucedido, False caso contrário.
    """
    for attempt in range(max_attempts):
        try:
            await page.click(selector, timeout=timeout * 1000)
            print(f"Clique bem-sucedido (tentativa {attempt + 1})")
            return True
        except Exception as e:
            print(f"Erro no clique (tentativa {attempt + 1}/{max_attempts}): {e}")
            if attempt < max_attempts - 1:
                await asyncio.sleep(1)
                continue
            else:
                return False
    return False

async def clicar_forcado(page, selector, timeout=20):
    """
    Força um clique via JavaScript quando o clique normal falha.

    Parâmetros:
    - page: Page do Playwright.
    - selector (str): Seletor do elemento (CSS ou xpath=...).
    - timeout (int): Tempo máximo de espera em segundos.

    Retorno:
    - bool: True se clique foi bem-sucedido, False caso contrário.
    """
    try:
        # Primeiro tenta o clique normal
        await page.click(selector, timeout=timeout * 1000)
        print("Clique normal bem-sucedido")
        return True
    except Exception as e:
        print(f"Clique normal falhou, tentando clique forçado: {e}")
        
        try:
            # Clique forçado via JavaScript
            if selector.startswith('xpath='):
                # Para XPath, usa evaluate com XPath
                xpath = selector.replace('xpath=', '')
                await page.evaluate(f"""
                    const element = document.evaluate('{xpath}', document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null).singleNodeValue;
                    if (element) element.click();
                """)
            else:
                # Para CSS selector
                await page.evaluate(f'document.querySelector("{selector}").click()')
            
            print("Clique forçado via JavaScript bem-sucedido")
            return True
        except Exception as js_error:
            print(f"Clique forçado também falhou: {js_error}")
            logging.error(f"Falha total ao clicar no elemento {selector}: {js_error}")
            return False

async def clicar_com_scroll(page, selector, timeout=20):
    """
    Tenta clicar em um elemento fazendo scroll até ele primeiro.

    Parâmetros:
    - page: Page do Playwright.
    - selector (str): Seletor do elemento (CSS ou xpath=...).
    - timeout (int): Tempo máximo de espera em segundos.

    Retorno:
    - bool: True se clique foi bem-sucedido, False caso contrário.
    """
    try:
        # Aguarda o elemento aparecer
        elemento = await page.wait_for_selector(selector, state='visible', timeout=timeout * 1000)
        
        if elemento:
            # Faz scroll até o elemento
            await elemento.scroll_into_view_if_needed()
            await asyncio.sleep(0.5)  # Pequena pausa após o scroll
            
            # Tenta clicar
            await elemento.click()
            print("Clique com scroll bem-sucedido")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"Erro no clique com scroll: {e}")
        logging.error(f"Erro ao clicar com scroll no elemento {selector}: {e}")
        return False

async def clicar_robusto(page, selector, timeout=20):
    """
    Método robusto que tenta várias estratégias de clique.

    Parâmetros:
    - page: Page do Playwright.
    - selector (str): Seletor do elemento (CSS ou xpath=...).
    - timeout (int): Tempo máximo de espera em segundos.

    Retorno:
    - bool: True se clique foi bem-sucedido, False caso contrário.
    """
    print(f"Tentando clique robusto no elemento: {selector}")
    
    # Estratégia 1: Clique normal
    if await clicar_com_retry(page, selector, timeout, max_attempts=2):
        return True
    
    # Estratégia 2: Clique com scroll
    if await clicar_com_scroll(page, selector, timeout):
        return True
    
    # Estratégia 3: Clique forçado via JavaScript
    if await clicar_forcado(page, selector, timeout):
        return True
    
    print(f"Todas as estratégias de clique falharam para: {selector}")
    return False