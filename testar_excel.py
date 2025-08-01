"""
Teste da funcionalidade de leitura do Excel
"""

from Config.excel_reader import obter_dados_excel, validar_estrutura_excel, corrigir_endereco
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def testar_leitura_excel():
    """Testa a leitura completa do Excel"""
    
    print("🔍 Testando funcionalidade de leitura do Excel")
    print("=" * 50)
    
    # 1. Validar estrutura
    print("\n1️⃣ Validando estrutura do Excel...")
    valido = validar_estrutura_excel("cir_wf.xlsx")
    print(f"   Estrutura válida: {'✅ SIM' if valido else '❌ NÃO'}")
    
    if not valido:
        print("   ❌ Arquivo Excel inválido ou não encontrado")
        return
    
    # 2. Ler dados
    print("\n2️⃣ Lendo dados do Excel...")
    dados = obter_dados_excel("cir_wf.xlsx", limite=3)
    print(f"   Registros lidos: {len(dados)}")
    
    if not dados:
        print("   ❌ Nenhum dado encontrado")
        return
    
    # 3. Exibir primeiro registro
    print("\n3️⃣ Primeiro registro:")
    primeiro = dados[0]
    print(f"   ID: {primeiro['id']}")
    print(f"   CIR: {primeiro['cod_cir_ponta']}")
    print(f"   Regional: {primeiro['regional']}")
    print(f"   Tecnologia: {primeiro['tecnologia']}")
    print(f"   Serviço: {primeiro['servico']}")
    print(f"   Atividade Remota: {primeiro['atividade_remota']}")
    print(f"   PCL: {primeiro['pcl']}")
    print(f"   Endereço: {primeiro['endereco'][:60]}...")
    
    # 4. Teste de correção de endereço
    print("\n4️⃣ Teste de correção de endereço:")
    endereco_problematico = "GRANJA DO TORTONúmero 0,- Complemento: -,- Bairro: GRANJA DO TORTO,- Cidade: BRASILIA                                          ,- UF: DF"
    endereco_corrigido = corrigir_endereco(endereco_problematico)
    print(f"   Original: {endereco_problematico[:50]}...")
    print(f"   Corrigido: {endereco_corrigido}")
    
    # 5. Verificar novos campos
    print("\n5️⃣ Novos campos do Excel:")
    for i, registro in enumerate(dados[:3], 1):
        print(f"   Registro {i}: Atividade Remota = {registro['atividade_remota']}, PCL = {registro['pcl']}")
    
    print(f"\n✅ Teste concluído! Sistema pronto para usar Excel.")
    print(f"📊 Total de registros disponíveis: {len(dados)}")


if __name__ == "__main__":
    testar_leitura_excel()
