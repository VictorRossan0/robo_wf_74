import asyncio
from playwright.async_api import Page
import logging

async def espera_gif_carregamento(page: Page, timeout: int = 60):
    """
    Aguarda o desaparecimento do gif de carregamento identificado pelo id 'loaderBackGround2'.

    Parâmetros:
    - page: Page do Playwright.
    - timeout (int): Tempo máximo de espera em segundos. Padrão é 60 segundos.

    """
    try:
        # Aguarda até que o elemento não esteja mais presente ou visível
        await page.wait_for_selector('#loaderBackGround2', state='hidden', timeout=timeout * 1000)
        logging.info("Gif de carregamento concluído")
    except Exception as e:
        # Se o elemento não existir, isso também é considerado sucesso
        try:
            # Verifica se o elemento existe
            elemento = await page.query_selector('#loaderBackGround2')
            if elemento:
                # Se existe, aguarda desaparecer
                await page.wait_for_selector('#loaderBackGround2', state='detached', timeout=timeout * 1000)
                logging.info("Gif de carregamento concluído (detached)")
            else:
                # Se não existe, considera como já carregado
                logging.info("Gif de carregamento não encontrado (já concluído)")
        except Exception as inner_e:
            logging.warning(f"Timeout ou erro ao esperar o gif de carregamento desaparecer: {inner_e}")

async def espera_elemento_selecionavel(page: Page, xpath: str, timeout: int = 60):
    """
    Aguarda até que o elemento identificado pelo xpath esteja clicável.

    Parâmetros:
    - page: Page do Playwright.
    - xpath (str): XPath do elemento.
    - timeout (int): Tempo máximo de espera em segundos. Padrão é 60 segundos.

    Retorno:
    - elemento Playwright ElementHandle ou None se não encontrado.
    """
    try:
        # Aguarda o elemento estar visível e habilitado (clicável)
        elemento = await page.wait_for_selector(f'xpath={xpath}', state='visible', timeout=timeout * 1000)
        
        # Verifica se o elemento está habilitado
        if elemento and await elemento.is_enabled():
            return elemento
        else:
            logging.warning(f"Elemento encontrado mas não está habilitado ({xpath})")
            return None
            
    except Exception as e:
        logging.error(f"Erro ao esperar elemento selecionável ({xpath}): {e}")
        return None

async def remover_overlay_js(page: Page):
    """
    Remove overlays via JavaScript.
    Remove o elemento com a classe 'v-overlay--active', caso ele esteja presente na página.

    Parâmetros:
    - page: Page do Playwright.

    Retorno:
    - bool: True se sucesso, False se erro.
    """
    try:
        await page.evaluate("""
            var overlay = document.querySelector('.v-overlay--active');
            if (overlay) {
                overlay.style.display = 'none';
                overlay.classList.remove('v-overlay--active');
            }
        """)
        logging.info("Overlay removido via JavaScript.")
        return True
    except Exception as e:
        logging.error(f"Erro ao remover o overlay: {e}")
        return False

async def espera_elemento_visivel(page: Page, selector: str, timeout: int = 30):
    """
    Aguarda até que o elemento esteja visível na página.

    Parâmetros:
    - page: Page do Playwright.
    - selector (str): Seletor do elemento (CSS ou xpath=...).
    - timeout (int): Tempo máximo de espera em segundos. Padrão é 30 segundos.

    Retorno:
    - elemento Playwright ElementHandle ou None se não encontrado.
    """
    try:
        elemento = await page.wait_for_selector(selector, state='visible', timeout=timeout * 1000)
        return elemento
    except Exception as e:
        logging.error(f"Erro ao esperar elemento visível ({selector}): {e}")
        return None

async def espera_elemento_presente(page: Page, selector: str, timeout: int = 30):
    """
    Aguarda até que o elemento esteja presente no DOM (mesmo que não visível).

    Parâmetros:
    - page: Page do Playwright.
    - selector (str): Seletor do elemento (CSS ou xpath=...).
    - timeout (int): Tempo máximo de espera em segundos. Padrão é 30 segundos.

    Retorno:
    - elemento Playwright ElementHandle ou None se não encontrado.
    """
    try:
        elemento = await page.wait_for_selector(selector, state='attached', timeout=timeout * 1000)
        return elemento
    except Exception as e:
        logging.error(f"Erro ao esperar elemento presente ({selector}): {e}")
        return None

async def espera_elemento_ausente(page: Page, selector: str, timeout: int = 30):
    """
    Aguarda até que o elemento não esteja mais presente no DOM.

    Parâmetros:
    - page: Page do Playwright.
    - selector (str): Seletor do elemento (CSS ou xpath=...).
    - timeout (int): Tempo máximo de espera em segundos. Padrão é 30 segundos.

    Retorno:
    - bool: True se elemento desapareceu, False se timeout.
    """
    try:
        await page.wait_for_selector(selector, state='detached', timeout=timeout * 1000)
        return True
    except Exception as e:
        logging.error(f"Erro ao esperar elemento ausente ({selector}): {e}")
        return False

async def espera_carregamento_completo(page: Page, timeout: int = 30):
    """
    Aguarda até que a página esteja completamente carregada.

    Parâmetros:
    - page: Page do Playwright.
    - timeout (int): Tempo máximo de espera em segundos. Padrão é 30 segundos.

    Retorno:
    - bool: True se carregou, False se timeout.
    """
    try:
        # Aguarda o estado 'networkidle' (sem requisições de rede por 500ms)
        await page.wait_for_load_state('networkidle', timeout=timeout * 1000)
        logging.info("Página carregada completamente")
        return True
    except Exception as e:
        logging.warning(f"Timeout ou erro ao aguardar carregamento completo: {e}")
        return False
