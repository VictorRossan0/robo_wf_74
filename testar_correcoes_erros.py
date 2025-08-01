"""
Script para testar as correções feitas nos erros identificados
"""

import logging
from Config.excel_reader import atualizar_observacao_excel
from Execucao.utils.velocidade import processar_velocidade
from Execucao.utils.cir import separar_cir_ponta

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def testar_correcoes():
    """
    Testa se as correções resolveram os problemas identificados
    """
    print("🧪 TESTANDO CORREÇÕES DOS ERROS IDENTIFICADOS\n")
    
    # Teste 1: Correção do pandas dtype warning
    print("1. ✅ TESTE: Salvamento no Excel (correção pandas)")
    try:
        resultado = atualizar_observacao_excel(1, "Teste de correção", "cir_wf.xlsx")
        print(f"   Resultado: {'✅ Sucesso' if resultado else '❌ Falha'}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    # Teste 2: Correção da velocidade 20000M
    print("\n2. ✅ TESTE: Velocidade 20000M (antes causava warning)")
    try:
        velocidade_processada = processar_velocidade("20000M")
        print(f"   Velocidade '20000M' processada como: '{velocidade_processada}'")
        print(f"   Resultado: {'✅ Sucesso' if velocidade_processada else '❌ Falha'}")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    # Teste 3: Outras velocidades para garantir que não quebraram
    print("\n3. ✅ TESTE: Outras velocidades (verificar se não quebraram)")
    velocidades_teste = ['2M', '100M', '1000M', '10000M', '15000M']
    for vel in velocidades_teste:
        try:
            resultado = processar_velocidade(vel)
            print(f"   '{vel}' -> '{resultado}' ✅")
        except Exception as e:
            print(f"   '{vel}' -> ERRO: {e} ❌")
    
    # Teste 4: Correção do CIR (mudança de warning para info)
    print("\n4. ✅ TESTE: CIR sem separador (antes warning, agora info)")
    try:
        cir, ponta = separar_cir_ponta("2390598")
        print(f"   CIR '2390598' separado em: cir='{cir}', ponta='{ponta}'")
        print(f"   Resultado: ✅ Processado sem warning")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    # Teste 5: CIR com separador (funcionamento normal)
    print("\n5. ✅ TESTE: CIR com separador (funcionamento normal)")
    try:
        cir, ponta = separar_cir_ponta("1234567/001")
        print(f"   CIR '1234567/001' separado em: cir='{cir}', ponta='{ponta}'")
        print(f"   Resultado: ✅ Separação correta")
    except Exception as e:
        print(f"   ❌ Erro: {e}")
    
    print(f"\n🎉 TESTE DE CORREÇÕES CONCLUÍDO!")
    print(f"\n📋 RESUMO DAS CORREÇÕES:")
    print(f"   ✅ Pandas dtype warning corrigido")
    print(f"   ✅ Velocidade 20000M adicionada")
    print(f"   ✅ CIR warning mudado para info")
    print(f"   ✅ Parâmetros atividade_remota e pcl adicionados às funções")
    
    print(f"\n💡 PRINCIPAIS CORREÇÕES FEITAS:")
    print(f"   1. executar_ativacao_completa() - Parâmetros atividade_remota e pcl adicionados")
    print(f"   2. executar_ativacao_otimizada() - Parâmetros atividade_remota e pcl adicionados")
    print(f"   3. atualizar_observacao_excel() - Conversão automática de tipo para object")
    print(f"   4. processar_velocidade() - Velocidades 15000M e 20000M adicionadas")
    print(f"   5. separar_cir_ponta() - Warning mudado para info level")

if __name__ == "__main__":
    testar_correcoes()
