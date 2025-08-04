#!/usr/bin/env python3
"""
Teste específico para depurar o problema de detecção de "Nenhum resultado encontrado"
"""

import asyncio
import logging
from playwright.async_api import async_playwright

# Configurar logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

async def simular_cenario_nenhum_resultado():
    """Simula o cenário exato que está falhando"""
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Com interface para debug
        context = await browser.new_context()
        page = await context.new_page()
        
        # Criar HTML que simula o cenário real
        html_nenhum_resultado = '''
        <!DOCTYPE html>
        <html>
        <head><title>Teste Nenhum Resultado</title></head>
        <body>
            <form id="Form1">
                <div class="pageh">
                    <div class="main">
                        <div>
                            <table class="grid-view" cellspacing="0" cellpadding="0" id="MainContent_grdResultadoPesquisa" style="color:#333333;font-size:11px;width:100%;border-collapse:collapse;cursor:pointer;">
                                <tbody>
                                    <tr>
                                        <td colspan="12">Nenhum resultado encontrado.</td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </form>
        </body>
        </html>
        '''
        
        await page.set_content(html_nenhum_resultado)
        
        print("🧪 [TESTE] Página carregada com HTML de 'Nenhum resultado encontrado'")
        
        # Importar e testar nossa função de detecção
        try:
            # Copiar a lógica de detecção do arquivo pesquisa.py
            seletores_nenhum_resultado = [
                '//*[@id="MainContent_grdResultadoPesquisa"]//td[@colspan="12"]',
                '//*[@id="MainContent_grdResultadoPesquisa"]//td[contains(text(), "Nenhum resultado")]',
                '//*[@id="MainContent_grdResultadoPesquisa"]//td[@colspan="12"][contains(text(), "Nenhum resultado encontrado")]',
                '//*[@id="MainContent_grdResultadoPesquisa"]/tbody/tr/td[contains(text(), "Nenhum resultado encontrado")]',
                '#MainContent_grdResultadoPesquisa tbody tr td',
                '//td[contains(text(), "Nenhum resultado encontrado")]',
                '//*[contains(text(), "Nenhum resultado encontrado")]',
                '#MainContent_grdResultadoPesquisa td[colspan="12"]',
                'table.grid-view td[colspan="12"]'
            ]
            
            print("🔍 Testando seletores de detecção...")
            
            nenhum_resultado_encontrado = False
            for i, seletor in enumerate(seletores_nenhum_resultado, 1):
                try:
                    print(f"   Testando seletor {i}: {seletor}")
                    elementos = await page.query_selector_all(seletor)
                    
                    if elementos:
                        print(f"   ✅ Seletor {i} encontrou {len(elementos)} elementos")
                        
                        for j, elemento in enumerate(elementos, 1):
                            texto_elemento = await elemento.text_content()
                            print(f"      Elemento {j}: '{texto_elemento}'")
                            
                            if texto_elemento:
                                texto_limpo = texto_elemento.strip().lower()
                                condicoes_nenhum_resultado = [
                                    "nenhum resultado encontrado" in texto_limpo,
                                    "nenhum resultado encontrado." in texto_limpo,
                                    "nenhum resultado" in texto_limpo and "encontrado" in texto_limpo,
                                    texto_limpo == "nenhum resultado encontrado.",
                                    texto_limpo == "nenhum resultado encontrado"
                                ]
                                
                                print(f"      Texto limpo: '{texto_limpo}'")
                                print(f"      Condições: {condicoes_nenhum_resultado}")
                                
                                if any(condicoes_nenhum_resultado):
                                    print(f"   🎯 SUCESSO! Detecção funcionou com seletor {i}")
                                    nenhum_resultado_encontrado = True
                                    break
                        
                        if nenhum_resultado_encontrado:
                            break
                    else:
                        print(f"   ❌ Seletor {i} não encontrou elementos")
                        
                except Exception as e:
                    print(f"   ❌ Erro com seletor {i}: {e}")
                    continue
            
            if nenhum_resultado_encontrado:
                print("✅ RESULTADO FINAL: 'novo_projeto' seria retornado")
                resultado = "novo_projeto"
            else:
                print("❌ RESULTADO FINAL: 'projeto_existe' seria retornado (PROBLEMA!)")
                resultado = "projeto_existe"
                
            print(f"\n📊 Resultado do teste: {resultado}")
            
            # Aguardar para inspeção visual
            print("\n⏳ Página ficará aberta por 10 segundos para inspeção...")
            await asyncio.sleep(10)
            
        except Exception as e:
            print(f"❌ Erro durante teste: {e}")
        
        finally:
            await browser.close()

async def main():
    """Função principal do teste"""
    print("🚀 Teste de Detecção de 'Nenhum resultado encontrado'")
    print("=" * 60)
    
    await simular_cenario_nenhum_resultado()
    
    print("\n" + "=" * 60)
    print("📋 Instruções para próximos passos:")
    print("   1. Se o teste PASSOU: O problema pode estar no ambiente real")
    print("   2. Se o teste FALHOU: Precisamos ajustar os seletores")
    print("   3. Execute o robô real e compare os logs")

if __name__ == "__main__":
    asyncio.run(main())
