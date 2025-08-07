"""
SISTEMA ROBUSTO PARA BOTÃO "CANCELAR REPLICAR ITEM"
Resolve timeouts de 60 segundos com múltiplas estratégias
"""
import asyncio
import logging
from Config.timeouts import ELEMENT_TIMEOUT

async def lidar_com_cancelar_replicar_item(page, timeout=30000):
    """
    Sistema SUPER ROBUSTO para lidar com o botão "Cancelar Replicar Item"
    
    Args:
        page: Página Playwright
        timeout: Timeout em milissegundos (padrão: 30s em vez de 60s)
    
    Returns:
        bool: True se conseguiu lidar com o botão, False caso contrário
    """
    try:
        logging.info("🔍 Verificando necessidade do botão 'Cancelar Replicar Item'...")
        
        # Estratégia 1: Verificar se o botão realmente existe
        seletores_cancelar = [
            '//*[@id="MainContent_btnCancelarReplicarItem"]',
            '//input[@value="Cancelar Replicar Item"]',
            '//button[contains(text(), "Cancelar Replicar")]',
            '//input[contains(@id, "CancelarReplicar")]',
            '//button[contains(@id, "CancelarReplicar")]',
            '[value*="Cancelar Replicar"]',
            'input[type="button"][value*="Cancelar"]'
        ]
        
        botao_encontrado = False
        
        # Verifica se algum seletor encontra o botão (timeout reduzido)
        for i, seletor in enumerate(seletores_cancelar, 1):
            try:
                logging.info(f"📋 Tentativa {i}: {seletor}")
                
                # Aguarda apenas 5 segundos por seletor
                elemento = await page.wait_for_selector(seletor, timeout=5000)
                
                if elemento:
                    # Verifica se está visível e habilitado
                    is_visible = await elemento.is_visible()
                    is_enabled = await elemento.is_enabled()
                    
                    if is_visible and is_enabled:
                        await elemento.click()
                        logging.info(f"✅ Botão 'Cancelar Replicar Item' clicado com seletor {i}")
                        botao_encontrado = True
                        break
                    else:
                        logging.info(f"⚠️ Botão encontrado mas não visível/habilitado com seletor {i}")
                        
            except Exception as e:
                logging.debug(f"Seletor {i} falhou: {e}")
                continue
        
        # Estratégia 2: Se não encontrou, verificar se realmente é necessário
        if not botao_encontrado:
            logging.info("🤔 Botão não encontrado - verificando se é realmente necessário...")
            
            # Verifica se está em uma página de replicação
            indicadores_replicacao = [
                '//span[contains(text(), "replicar")]',
                '//div[contains(text(), "Replicar")]',
                '//*[contains(@id, "Replicar")]'
            ]
            
            em_replicacao = False
            for indicador in indicadores_replicacao:
                try:
                    elemento = await page.query_selector(indicador)
                    if elemento and await elemento.is_visible():
                        em_replicacao = True
                        break
                except:
                    continue
            
            if not em_replicacao:
                logging.info("ℹ️ Não parece estar em processo de replicação - botão não necessário")
                return True
            else:
                logging.warning("⚠️ Em processo de replicação mas botão não encontrado")
        
        # Estratégia 3: JavaScript fallback para forçar clique
        if not botao_encontrado:
            logging.info("🔄 Tentativa JavaScript para encontrar botão...")
            try:
                resultado = await page.evaluate("""
                    () => {
                        // Busca por elementos que contenham "Cancelar" e "Replicar"
                        const elementos = Array.from(document.querySelectorAll('input, button'));
                        
                        for (let elemento of elementos) {
                            const value = elemento.value || elemento.textContent || '';
                            if (value.includes('Cancelar') && value.includes('Replicar')) {
                                if (elemento.offsetParent !== null) { // Visível
                                    elemento.click();
                                    return true;
                                }
                            }
                        }
                        return false;
                    }
                """)
                
                if resultado:
                    logging.info("✅ Botão clicado via JavaScript")
                    botao_encontrado = True
                    
            except Exception as e:
                logging.error(f"Erro no JavaScript fallback: {e}")
        
        # Estratégia 4: Aguardar um pouco e tentar novamente
        if not botao_encontrado:
            logging.info("⏳ Aguardando 3 segundos e tentando novamente...")
            await asyncio.sleep(3)
            
            # Última tentativa rápida
            try:
                elemento = await page.wait_for_selector(
                    '//*[@id="MainContent_btnCancelarReplicarItem"]', 
                    timeout=5000
                )
                if elemento and await elemento.is_visible():
                    await elemento.click()
                    logging.info("✅ Botão encontrado na última tentativa")
                    botao_encontrado = True
            except:
                pass
        
        if botao_encontrado:
            # Aguarda o processamento do clique
            await asyncio.sleep(1)
            logging.info("✅ Processamento do botão 'Cancelar Replicar Item' concluído")
            return True
        else:
            logging.warning("⚠️ Botão 'Cancelar Replicar Item' não encontrado - prosseguindo sem ele")
            return False
            
    except Exception as e:
        logging.error(f"❌ Erro ao lidar com botão 'Cancelar Replicar Item': {e}")
        return False

async def verificar_estado_replicacao(page):
    """
    Verifica se a página está em estado de replicação
    
    Returns:
        bool: True se está replicando, False caso contrário
    """
    try:
        indicadores = [
            '//*[contains(text(), "replicando")]',
            '//*[contains(text(), "Replicar")]',
            '//*[@id="MainContent_btnCancelarReplicarItem"]',
            '//span[contains(text(), "Item replicado")]'
        ]
        
        for indicador in indicadores:
            try:
                elemento = await page.query_selector(indicador)
                if elemento and await elemento.is_visible():
                    return True
            except:
                continue
                
        return False
        
    except Exception as e:
        logging.error(f"Erro ao verificar estado de replicação: {e}")
        return False
