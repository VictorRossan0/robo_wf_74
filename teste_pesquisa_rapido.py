#!/usr/bin/env python3
"""
Teste rápido para verificar se a correção está funcionando
Executa apenas até a parte da pesquisa
"""

import asyncio
import logging
import os
from playwright.async_api import async_playwright
from dotenv import load_dotenv

# Configurar logging mais detalhado
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("teste_pesquisa_debug.log", encoding="utf-8")
    ]
)

# Load environment variables
load_dotenv()

async def teste_pesquisa_rapido():
    """Teste rápido da pesquisa com um CIR específico"""
    
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=False,  # Com interface para debug
                channel="msedge"
            )
            context = await browser.new_context()
            page = await context.new_page()
            
            print("🚀 Iniciando teste rápido de pesquisa...")
            
            # Importar as funções necessárias
            from Execucao.login import preencher_captcha_e_enviar
            from Execucao.utils.pesquisa import preencher_pesquisa
            from Execucao.services.espera_gif import espera_elemento_selecionavel, espera_gif_carregamento
            from Execucao.services.tratar_alerta import tratar_alerta
            
            # Configurar handler de diálogos
            await tratar_alerta(page)
            
            # Fazer login
            print("🔑 Fazendo login...")
            login_ok = await preencher_captcha_e_enviar(
                page, os.getenv('LOGIN_WF'), os.getenv('SENHA_WF')
            )
            
            if not login_ok:
                print("❌ Login falhou")
                return
                
            print("✅ Login realizado com sucesso!")
            
            # Navegar para consulta
            print("🔍 Navegando para página de consulta...")
            await page.goto("https://wfep.oi.net.br/wfep/relatorios/consulta/default.aspx")
            await espera_gif_carregamento(page)
            
            # Selecionar regional (teste com RCO)
            print("🏢 Selecionando regional...")
            regional_select = await espera_elemento_selecionavel(page, '//*[@id="MainContent_cboRegional"]')
            if regional_select:
                await regional_select.click()
                await regional_select.select_option(value='RCO')
                await espera_gif_carregamento(page)
                print("✅ Regional RCO selecionada")
            
            # Teste com um CIR que provavelmente não existe
            cir_teste = "9999999"  # CIR que provavelmente não existe
            print(f"🔎 Testando pesquisa com CIR: {cir_teste}")
            
            # Executar nossa função de pesquisa
            resultado = await preencher_pesquisa(page, cir_teste)
            
            print(f"\n📊 RESULTADO DA PESQUISA: {resultado}")
            
            if resultado == "novo_projeto":
                print("✅ SUCESSO: Detectou corretamente que deve criar novo projeto!")
            elif resultado == "projeto_existe":
                print("⚠️  ATENÇÃO: Detectou que projeto existe - pode estar correto ou incorreto")
            else:
                print("❌ ERRO: Resultado inesperado")
            
            # Aguardar para inspeção
            print("\n⏳ Aguardando 15 segundos para inspeção da página...")
            await asyncio.sleep(15)
            
            await browser.close()
            
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        logging.exception("Erro durante teste")

async def main():
    """Função principal"""
    print("🧪 Teste Rápido de Pesquisa - Detecção de 'Nenhum resultado encontrado'")
    print("=" * 70)
    
    await teste_pesquisa_rapido()
    
    print("\n" + "=" * 70)
    print("📋 Verificar arquivo 'teste_pesquisa_debug.log' para logs detalhados")

if __name__ == "__main__":
    asyncio.run(main())
