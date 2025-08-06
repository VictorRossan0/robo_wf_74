#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste da função verificar_status_finalizados
Script para testar se a verificação padronizada de status está funcionando corretamente
"""

import asyncio
import sys
import os

# Adiciona o diretório raiz ao path para importar módulos
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import da função de verificação
from Execucao.executar_ativacao import verificar_status_finalizados

class MockPage:
    """Classe mock para simular a página do Playwright"""
    
    def __init__(self, status_text="Finalizado"):
        self.status_text = status_text
    
    async def wait_for_selector(self, selector, timeout=5000):
        # Simula que encontrou o elemento
        return MockElement(self.status_text)
    
    async def query_selector(self, selector):
        # Simula que encontrou o elemento  
        return MockElement("2451270/A")

class MockElement:
    """Classe mock para simular elemento HTML"""
    
    def __init__(self, text):
        self._text = text
    
    async def text_content(self):
        return self._text

async def testar_status_finalizado():
    """Testa caso de status finalizado"""
    print("=== TESTE 1: Status 'Finalizado' ===")
    
    mock_page = MockPage("Finalizado")
    deve_pular, numero_projeto, status = await verificar_status_finalizados(mock_page, "12345")
    
    print(f"Deve pular: {deve_pular}")
    print(f"Número projeto: {numero_projeto}")
    print(f"Status: {status}")
    print(f"Resultado esperado: deve_pular=True")
    print(f"✅ SUCESSO" if deve_pular else "❌ FALHA")
    print()

async def testar_status_cancelado():
    """Testa caso de status cancelado"""
    print("=== TESTE 2: Status 'Cancelado' ===")
    
    mock_page = MockPage("Cancelado")
    deve_pular, numero_projeto, status = await verificar_status_finalizados(mock_page, "12345")
    
    print(f"Deve pular: {deve_pular}")
    print(f"Número projeto: {numero_projeto}")
    print(f"Status: {status}")
    print(f"Resultado esperado: deve_pular=True")
    print(f"✅ SUCESSO" if deve_pular else "❌ FALHA")
    print()

async def testar_status_aberto():
    """Testa caso de status aberto (deve continuar)"""
    print("=== TESTE 3: Status 'Aberto' ===")
    
    mock_page = MockPage("Aberto")
    deve_pular, numero_projeto, status = await verificar_status_finalizados(mock_page, "12345")
    
    print(f"Deve pular: {deve_pular}")
    print(f"Número projeto: {numero_projeto}")
    print(f"Status: {status}")
    print(f"Resultado esperado: deve_pular=False")
    print(f"✅ SUCESSO" if not deve_pular else "❌ FALHA")
    print()

async def testar_status_agendado():
    """Testa caso de status agendado"""
    print("=== TESTE 4: Status 'Agendado' ===")
    
    mock_page = MockPage("Agendado")
    deve_pular, numero_projeto, status = await verificar_status_finalizados(mock_page, "12345")
    
    print(f"Deve pular: {deve_pular}")
    print(f"Número projeto: {numero_projeto}")
    print(f"Status: {status}")
    print(f"Resultado esperado: deve_pular=True")
    print(f"✅ SUCESSO" if deve_pular else "❌ FALHA")
    print()

async def main():
    """Executa todos os testes"""
    print("🔍 TESTANDO FUNÇÃO verificar_status_finalizados")
    print("=" * 50)
    print()
    
    await testar_status_finalizado()
    await testar_status_cancelado()
    await testar_status_aberto()
    await testar_status_agendado()
    
    print("=" * 50)
    print("🏁 TESTES CONCLUÍDOS")
    print()
    print("✅ Se todos os testes passaram, a função está funcionando corretamente!")
    print("📋 A verificação padronizada de status está aplicada em:")
    print("   - executar_apenas_ativacao()")
    print("   - executar_preenchimentos_pre_ativacao()")
    print("   - executar_preenchimentos_ativacao()")
    print()
    print("✨ Status verificados consistentemente:")
    print("   - finalizado, cancelado, agendado")
    print("   - falha na execução, em análise")
    print("   - pronto pra execução, falha de ativação")

if __name__ == "__main__":
    asyncio.run(main())
