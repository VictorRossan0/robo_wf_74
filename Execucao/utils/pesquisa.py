import time
import logging
import asyncio
from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento

async def preencher_pesquisa(page, cod_cir):
    """
    Preenche e executa a pesquisa pelo código CIR no sistema via Playwright.

    Parâmetros:
    - page: Página do Playwright.
    - cod_cir (str): Código CIR a ser pesquisado.
    
    Retorna:
    - "novo_projeto": Se não encontrou nenhum resultado (deve criar novo projeto)
    - "projeto_existe": Se encontrou resultados (projeto já existe)
    - False: Se houve erro durante o processo
    """
    # 1. Selecionar campo de pesquisa
    elemento_pesquisar = await espera_elemento_selecionavel(
        page, '//*[@id="MainContent_ddlCampoPesquisa_0"]')
    if elemento_pesquisar is None:
        logging.error("Erro ao esperar elemento selecionável (//*[@id=\"MainContent_ddlCampoPesquisa_0\"])")
        return False

    await elemento_pesquisar.click()
    logging.info("Click em 'Pesquisar Por'")

    await elemento_pesquisar.select_option(value='576_String_Cod. CIR 1')
    logging.info("Selecionando a Cod. CIR 1")

    await espera_gif_carregamento(page)

    # 2. Preencher campo CIR
    elemento_input = await espera_elemento_selecionavel(
        page, '//*[@id="MainContent_txtValor_0"]')
    if elemento_input is None:
        logging.error("Erro ao esperar elemento selecionável (//*[@id=\"MainContent_txtValor_0\"])")
        return False

    await elemento_input.click()
    logging.info("Click em 'Input'")

    await elemento_input.fill("")  # Limpar campo
    await elemento_input.fill(str(cod_cir))

    # 3. Executar pesquisa
    pesquisar = await espera_elemento_selecionavel(
        page, '//*[@id="MainContent_btnPesquisarBS"]')
    if pesquisar is None:
        logging.error("Erro ao esperar elemento selecionável (//*[@id=\"MainContent_btnPesquisarBS\"])")
        return False

    await pesquisar.click()
    logging.info("Click em 'Pesquisar'")

    await espera_gif_carregamento(page)
    
    # 4. DETECÇÃO SIMPLIFICADA: Verificar se retornou "Nenhum resultado encontrado"
    try:
        logging.info("🔍 Verificando resultado da pesquisa...")
        await asyncio.sleep(1)  # Aguardar página carregar
        
        # Obter todo o conteúdo da tabela de resultados
        conteudo_completo = await page.text_content('#MainContent_grdResultadoPesquisa')
        
        if conteudo_completo:
            conteudo_limpo = conteudo_completo.strip().lower()
            logging.info(f"� Conteúdo da tabela: '{conteudo_completo.strip()}'")
            
            # Verificação SIMPLES e DIRETA
            if "nenhum resultado encontrado" in conteudo_limpo:
                logging.info("🎯 DETECTADO: 'Nenhum resultado encontrado'")
                logging.info("🆕 RETORNANDO: novo_projeto")
                return "novo_projeto"
            else:
                logging.info("� Resultados encontrados - projeto existe")
                logging.info("♻️  RETORNANDO: projeto_existe") 
                return "projeto_existe"
        else:
            logging.warning("⚠️  Não foi possível obter conteúdo da tabela")
            return False
            
    except Exception as e:
        logging.error(f"❌ Erro ao verificar resultado da pesquisa: {e}")
        return False
