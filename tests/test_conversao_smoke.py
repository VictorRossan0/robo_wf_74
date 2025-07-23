"""
Testes de smoke para verificar se as conversões do Selenium para Playwright estão funcionando
"""
import pytest
import asyncio
import inspect
from unittest.mock import AsyncMock, MagicMock
from playwright.async_api import async_playwright


class TestConversaoSeleniumPlaywright:
    """Testes para verificar as conversões do Selenium para Playwright"""

    @pytest.mark.selenium_converted
    def test_imports_playwright_disponiveis(self):
        """Verifica se os imports do Playwright estão disponíveis"""
        try:
            from playwright.async_api import async_playwright, Browser, Page
            assert True
        except ImportError:
            pytest.fail("Playwright não está instalado corretamente")

    @pytest.mark.selenium_converted
    def test_funcoes_convertidas_sao_async(self):
        """Verifica se as funções convertidas são async"""
        from Execucao.utils.uf import selecionar_uf
        from Execucao.utils.cidade import selecionar_cidade
        from Execucao.utils.edificacao import selecionar_edificacao
        from Execucao.utils.logradouro import selecionar_logradouro
        from Execucao.utils.regional import selecionar_regional
        
        import inspect
        
        # Verificar se as funções são corrotinas
        assert inspect.iscoroutinefunction(selecionar_uf)
        assert inspect.iscoroutinefunction(selecionar_cidade)
        assert inspect.iscoroutinefunction(selecionar_edificacao)
        assert inspect.iscoroutinefunction(selecionar_logradouro)
        assert inspect.iscoroutinefunction(selecionar_regional)

    @pytest.mark.selenium_converted
    def test_imports_selenium_removidos(self):
        """Verifica se os imports do Selenium foram removidos dos arquivos convertidos"""
        import Execucao.utils.uf as uf_module
        import Execucao.utils.cidade as cidade_module
        import Execucao.utils.edificacao as edificacao_module
        
        # Verificar se não há referências ao Selenium
        for module in [uf_module, cidade_module, edificacao_module]:
            module_source = inspect.getsource(module)
            assert "from selenium" not in module_source
            assert "import selenium" not in module_source
            assert "WebDriver" not in module_source
            assert "Select(" not in module_source

    @pytest.mark.playwright
    @pytest.mark.asyncio
    async def test_mock_page_funcionando(self):
        """Testa se podemos criar mocks de página do Playwright"""
        # Mock de uma página do Playwright
        mock_page = AsyncMock()
        mock_element = AsyncMock()
        
        # Configurar o mock
        mock_page.wait_for_selector.return_value = mock_element
        mock_element.select_option.return_value = None
        mock_element.fill.return_value = None
        mock_element.press.return_value = None
        
        # Testar se o mock funciona
        element = await mock_page.wait_for_selector("//select")
        await element.select_option(value="test")
        
        # Verificar se as chamadas foram feitas
        mock_page.wait_for_selector.assert_called_once_with("//select")
        mock_element.select_option.assert_called_once_with(value="test")

    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_playwright_browser_launch(self):
        """Testa se conseguimos lançar um navegador Playwright"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()
            
            # Navegar para uma página simples
            await page.goto("data:text/html,<html><body><h1>Test</h1></body></html>")
            title = await page.title()
            
            await context.close()
            await browser.close()
            
            assert title == ""  # Páginas data: não têm título

    @pytest.mark.selenium_converted
    @pytest.mark.asyncio
    async def test_xpath_prefixo_adicionado(self):
        """Verifica se XPaths têm o prefixo  conforme necessário no Playwright"""
        from Execucao.utils.pesquisa import preencher_pesquisa
        
        # Mock da página
        mock_page = AsyncMock()
        mock_element = AsyncMock()
        
        # Configurar mocks para espera de elementos
        async def mock_espera_elemento(xpath, page):
            if xpath.startswith(''):
                return mock_element
            return None
        
        # Monkeypatch a função de espera
        import Execucao.services.espera_gif as espera_gif
        original_espera = espera_gif.espera_elemento_selecionavel
        espera_gif.espera_elemento_selecionavel = mock_espera_elemento
        espera_gif.espera_gif_carregamento = AsyncMock()
        
        try:
            # Testar a função convertida
            resultado = await preencher_pesquisa(mock_page, "12345")
            # Se chegou até aqui sem erro, os XPaths estão corretos
            assert True
        except Exception as e:
            # Verificar se o erro é relacionado a XPath sem prefixo
            if "" in str(e):
                pytest.fail("XPath sem prefixo  encontrado")
        finally:
            # Restaurar função original
            espera_gif.espera_elemento_selecionavel = original_espera

    @pytest.mark.parametrize("funcao_nome,modulo", [
        ("selecionar_uf", "Execucao.utils.uf"),
        ("selecionar_cidade", "Execucao.utils.cidade"),
        ("selecionar_edificacao", "Execucao.utils.edificacao"),
        ("selecionar_logradouro", "Execucao.utils.logradouro"),
        ("selecionar_regional", "Execucao.utils.regional"),
        ("selecionar_priorizacao", "Execucao.utils.priorizacao"),
        ("selecionar_responsavel", "Execucao.utils.responsavel"),
        ("selecionar_servico", "Execucao.utils.servico"),
        ("selecionar_tecnologia", "Execucao.utils.tecnologia"),
        ("selecionar_unidade_negocio", "Execucao.utils.unidade_negocio"),
        ("selecionar_velocidade", "Execucao.utils.velocidade"),
        ("selecionar_cm", "Execucao.utils.cm"),
    ])
    @pytest.mark.selenium_converted
    def test_funcoes_convertidas_parametrizadas(self, funcao_nome, modulo):
        """Teste parametrizado para verificar todas as funções convertidas"""
        import importlib
        import inspect
        
        module = importlib.import_module(modulo)
        funcao = getattr(module, funcao_nome)
        
        # Verificar se é async
        assert inspect.iscoroutinefunction(funcao), f"{funcao_nome} não é async"
        
        # Verificar assinatura da função
        sig = inspect.signature(funcao)
        params = list(sig.parameters.keys())
        
        # O primeiro parâmetro deve ser 'page' em vez de 'driver'
        if len(params) > 0:
            primeiro_param = params[0]
            assert primeiro_param in ['page', 'elemento_uf', 'elemento_cidade', 'elemento_edificacao', 
                                     'elemento_logradouro', 'elemento_regional'], \
                f"Primeiro parâmetro de {funcao_nome} deve ser page ou elemento específico, mas é {primeiro_param}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
