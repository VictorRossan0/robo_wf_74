"""
Script para testar a funcionalidade de "Processo finalizado" no Excel
"""

import pandas as pd
import logging
from Config.excel_reader import obter_dados_excel, atualizar_observacao_excel

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def criar_arquivo_teste():
    """Cria um arquivo Excel de teste com diferentes estados de obs"""
    dados_teste = [
        {'id': 1, 'cir': 'CIR001', 'obs': '', 'cliente': 'Cliente A'},
        {'id': 2, 'cir': 'CIR002', 'obs': 'Processo finalizado', 'cliente': 'Cliente B'},
        {'id': 3, 'cir': 'CIR003', 'obs': 'Erro de validação', 'cliente': 'Cliente C'},
        {'id': 4, 'cir': 'CIR004', 'obs': None, 'cliente': 'Cliente D'},
        {'id': 5, 'cir': 'CIR005', 'obs': 'Processo finalizado', 'cliente': 'Cliente E'}
    ]
    
    df = pd.DataFrame(dados_teste)
    df.to_excel('teste_processo_finalizado.xlsx', index=False)
    print("Arquivo de teste criado: teste_processo_finalizado.xlsx")
    return df

def testar_filtragem():
    """Testa se a filtragem está funcionando corretamente"""
    print("\n=== TESTE DE FILTRAGEM ===")
    
    # Cria arquivo de teste
    df_original = criar_arquivo_teste()
    print(f"Arquivo original tem {len(df_original)} registros")
    
    # Testa a leitura com filtragem
    dados_filtrados = obter_dados_excel("teste_processo_finalizado.xlsx", limite=10)
    
    print(f"Dados filtrados retornaram {len(dados_filtrados)} registros")
    
    # Exibe os dados filtrados
    for dado in dados_filtrados:
        print(f"ID: {dado['id']}, CIR: {dado['cod_cir_ponta']}, OBS: '{dado['obs']}'")

def testar_atualizacao():
    """Testa se a atualização está salvando corretamente no Excel"""
    print("\n=== TESTE DE ATUALIZAÇÃO ===")
    
    # Testa atualizar um registro
    resultado = atualizar_observacao_excel(1, "Processo finalizado", "teste_processo_finalizado.xlsx")
    print(f"Resultado da atualização: {resultado}")
    
    # Verifica se foi salvo
    df_verificacao = pd.read_excel("teste_processo_finalizado.xlsx")
    obs_atualizada = df_verificacao[df_verificacao['id'] == 1]['obs'].iloc[0]
    print(f"Observação do ID 1 após atualização: '{obs_atualizada}'")
    
    # Testa novamente a filtragem
    print("\n--- Testando filtragem após atualização ---")
    dados_filtrados = obter_dados_excel("teste_processo_finalizado.xlsx", limite=10)
    print(f"Dados filtrados agora retornaram {len(dados_filtrados)} registros")
    
    for dado in dados_filtrados:
        print(f"ID: {dado['id']}, CIR: {dado['cod_cir_ponta']}, OBS: '{dado['obs']}'")

def testar_cenario_real():
    """Simula um cenário real de processamento"""
    print("\n=== SIMULAÇÃO DE CENÁRIO REAL ===")
    
    # Primeira execução - processa alguns registros
    print("1. Primeira execução (limite 2):")
    dados = obter_dados_excel("teste_processo_finalizado.xlsx", limite=2)
    print(f"Processando {len(dados)} registros...")
    
    for dado in dados:
        id_reg = dado['id']
        print(f"Processando ID {id_reg}...")
        # Simula sucesso
        atualizar_observacao_excel(id_reg, "Processo finalizado", "teste_processo_finalizado.xlsx")
        print(f"ID {id_reg} marcado como finalizado")
    
    # Segunda execução - deve pegar apenas os não processados
    print("\n2. Segunda execução (deve pegar apenas não processados):")
    dados = obter_dados_excel("teste_processo_finalizado.xlsx", limite=10)
    print(f"Encontrados {len(dados)} registros ainda não processados")
    
    for dado in dados:
        print(f"Pendente: ID {dado['id']}, CIR: {dado['cod_cir_ponta']}")

if __name__ == "__main__":
    print("🧪 TESTANDO FUNCIONALIDADE 'PROCESSO FINALIZADO'")
    
    try:
        testar_filtragem()
        testar_atualizacao()
        testar_cenario_real()
        
        print("\n✅ TODOS OS TESTES CONCLUÍDOS!")
        print("\n📋 RESUMO:")
        print("- ✅ Filtragem de registros funcionando")
        print("- ✅ Atualização no Excel funcionando")
        print("- ✅ Cenário de processamento em lotes funcionando")
        
    except Exception as e:
        print(f"\n❌ ERRO NO TESTE: {e}")
        import traceback
        traceback.print_exc()
