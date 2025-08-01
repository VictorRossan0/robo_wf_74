"""
Teste da busca automática de arquivo
"""

from Config.excel_reader import obter_dados_excel, validar_estrutura_excel
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def testar_busca_automatica():
    """
    Testa se o sistema encontra automaticamente o arquivo em Downloads
    """
    print("🔍 TESTANDO BUSCA AUTOMÁTICA DE ARQUIVO\n")
    
    print("1. Testando validação da estrutura:")
    valido = validar_estrutura_excel("cir_wf.xlsx")
    print(f"   Resultado: {'✅ Válido' if valido else '❌ Inválido'}\n")
    
    print("2. Testando leitura de dados (apenas 3 primeiros):")
    dados = obter_dados_excel("cir_wf.xlsx", limite=3)
    
    if dados:
        print(f"   ✅ Dados lidos com sucesso: {len(dados)} registros")
        print(f"   📋 Primeira amostra:")
        for i, dado in enumerate(dados, 1):
            print(f"      {i}. ID: {dado['id']}, CIR: {dado['cod_cir_ponta']}, Cliente: {dado['cliente'][:30]}...")
    else:
        print("   ❌ Nenhum dado foi lido")
    
    print(f"\n🎉 TESTE CONCLUÍDO!")
    
    if dados:
        print(f"✅ Sistema encontrou e leu o arquivo automaticamente!")
        print(f"✅ Agora você pode executar 'python main.py' de qualquer lugar!")
    else:
        print(f"❌ Sistema não conseguiu encontrar o arquivo")

if __name__ == "__main__":
    testar_busca_automatica()
