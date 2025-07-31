"""
Utilitários para melhorar a robustez na localização de elementos
com múltiplos seletores de fallback e retry logic
"""
import asyncio
import logging
from Config.timeouts import *

async def encontrar_elemento_robusto(page, seletores, timeout=DEFAULT_TIMEOUT, max_retries=MAX_RETRIES):
    """
    Busca um elemento usando múltiplos seletores como fallback
    
    Args:
        page: Página do Playwright
        seletores: Lista de seletores para tentar
        timeout: Timeout para cada tentativa
        max_retries: Número máximo de tentativas
        
    Returns:
        Elemento encontrado ou None
    """
    for tentativa in range(max_retries):
        for i, seletor in enumerate(seletores):
            try:
                logging.info(f"Tentativa {tentativa + 1}: Testando seletor {i + 1}: {seletor[:50]}...")
                elemento = await page.wait_for_selector(seletor, timeout=timeout, state='visible')
                if elemento:
                    logging.info(f"[SUCESSO] Elemento encontrado com seletor {i + 1}")
                    return elemento
            except Exception as e:
                logging.warning(f"[AVISO] Seletor {i + 1} falhou: {str(e)[:100]}")
                continue
        
        if tentativa < max_retries - 1:
            logging.info(f"[RETRY] Aguardando {RETRY_DELAY}s antes da próxima tentativa...")
            await asyncio.sleep(RETRY_DELAY)
    
    logging.error("[ERRO] Todos os seletores e tentativas falharam")
    return None

async def clicar_elemento_robusto(page, seletores, timeout=DEFAULT_TIMEOUT, max_retries=MAX_RETRIES):
    """
    Clica em um elemento usando múltiplos seletores como fallback
    
    Args:
        page: Página do Playwright
        seletores: Lista de seletores para tentar
        timeout: Timeout para cada tentativa
        max_retries: Número máximo de tentativas
        
    Returns:
        True se conseguiu clicar, False caso contrário
    """
    elemento = await encontrar_elemento_robusto(page, seletores, timeout, max_retries)
    if elemento:
        try:
            await elemento.click()
            logging.info("[SUCESSO] Clique realizado com sucesso")
            return True
        except Exception as e:
            logging.error(f"[ERRO] Falha ao clicar no elemento: {e}")
    return False

# Seletores de fallback para elementos críticos do sistema
SELETORES_CONSULTA = [
    '//a[@href="/wfep/relatorios/consulta/default.aspx"]',
    '//a[normalize-space(text())="Consulta"]',
    '//*[@id="NavigationMenu"]/ul/li[5]/a',
    '//a[contains(@href, "consulta/default.aspx")]',
    '//a[@class="popout level1 static"][contains(@href, "consulta")]',
    '#NavigationMenu a[href*="consulta"]',
    'text=Consulta',
    'a:has-text("Consulta")',
    '[href*="consulta"]',
    'a[title*="Consulta"]'
]

SELETORES_BOTAO_SALVAR = [
    '//*[@id="MainContent_btnSalvarAvancar"]',
    '//*[@id="MainContent_btnSalvar"]',
    '//input[@value="Salvar e Avançar"]',
    '//input[@value="Salvar"]',
    '//button[contains(text(), "Salvar")]',
    '//input[contains(@id, "Salvar")]',
    '//button[contains(@id, "Salvar")]',
    '[value*="Salvar"]',
    'input[type="submit"][value*="Salvar"]'
]

SELETORES_BOTAO_OK = [
    '//*[@id="MainContent_btnOK"]',
    '//input[@value="OK"]',
    '//button[text()="OK"]',
    '//button[contains(text(), "OK")]',
    '//input[contains(@id, "btnOK")]',
    '//button[contains(@id, "btnOK")]',
    'input[name*="btnOK"]',
    'button[name*="btnOK"]',
    '[value="OK"]',
    'button:has-text("OK")'
]

SELETORES_CANCELAR_REPLICAR = [
    '//*[@id="MainContent_btnCancelarReplicarItem"]',
    '//input[@value="Cancelar Replicar Item"]',
    '//button[contains(text(), "Cancelar Replicar")]',
    '//input[contains(@id, "CancelarReplicar")]',
    '//button[contains(@id, "CancelarReplicar")]',
    '[value*="Cancelar Replicar"]',
    'input[type="button"][value*="Cancelar"]',
    'button:has-text("Cancelar")'
]

SELETORES_EM_AGENDAMENTO = [
    '//*[@id="MainContent_rdoItemFase_1"]',
    '//input[@type="radio"][@value="243"]',
    '//input[@type="radio"][contains(@name, "rdoItemFase")][@value="243"]',
    '//input[@type="radio"]:not([@value="A"]):not([@value="B"]):not([@value="Sim"]):not([@value="Não"])[@value="243"]',
    'input[type="radio"][value="243"]',
    'input[name*="rdoItemFase"][value="243"]'
]

async def aguardar_elemento_com_fallback(page, seletores_principais, seletores_fallback=None, timeout=DEFAULT_TIMEOUT):
    """
    Aguarda um elemento aparecer, primeiro tentando seletores principais,
    depois seletores de fallback se necessário
    """
    # Tenta seletores principais primeiro
    elemento = await encontrar_elemento_robusto(page, seletores_principais, timeout // 2)
    if elemento:
        return elemento
    
    # Se não encontrou e tem fallbacks, tenta os fallbacks
    if seletores_fallback:
        logging.info("[INFO] Tentando seletores de fallback...")
        elemento = await encontrar_elemento_robusto(page, seletores_fallback, timeout // 2)
    
    return elemento
