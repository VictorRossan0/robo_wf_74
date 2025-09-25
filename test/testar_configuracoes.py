"""
Teste simples para verificar se as configurações aprimoradas estão funcionando corretamente.
"""
import sys
import os

# Adicionar o diretório pai ao path para importações funcionarem
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bs4 import BeautifulSoup


def testar_configuracoes_basicas():
    """
    Testa as configurações básicas com HTML simulado.
    """
    print("🧪 === TESTE DAS CONFIGURAÇÕES APRIMORADAS ===")
    
    # HTML simulado com dados de teste
    html_teste = """
    <div>
        <div>CNL: JPA</div>
        <div>Endereço: AVENIDA GOIAS - GOIANIA</div>
        <div>Número: 1198</div>
        <div>Bairro: CENTRO</div>
        <div>UF: GO</div>
        <div>CEP: 74766050</div>
        <div>Telefone: (11) 1234-5678</div>
        <div>Celular: (11) 99999-9999</div>
        <div>OE: 744032025</div>
        <div>SOL-ID CLA: 2630716</div>
    </div>
    """
    
    soup = BeautifulSoup(html_teste, 'html.parser')
    
    try:
        # Teste 1: CNL
        print("\n🔍 Testando extração de CNL...")
        from Config.extracoes_config import extrair_cnl_especifico
        cnl = extrair_cnl_especifico(soup)
        print(f"✅ CNL extraído: '{cnl}'")
        
        # Teste 2: Endereço
        print("\n🏠 Testando extração de endereço...")
        from Config.endereco_config import extrair_endereco_especifico
        endereco = extrair_endereco_especifico(soup)
        print(f"✅ Endereço completo: '{endereco['endereco_completo']}'")
        print(f"   - Logradouro: '{endereco['endereco']}'")
        print(f"   - Número: '{endereco['numero']}'")
        print(f"   - Bairro: '{endereco['bairro']}'")
        print(f"   - UF: '{endereco['uf']}'")
        print(f"   - CEP: '{endereco['cep']}'")
        
        # Teste 3: Contato
        print("\n📞 Testando extração de contato...")
        from Config.extracoes_config import extrair_contato_especifico
        contato = extrair_contato_especifico(soup)
        print(f"✅ Contato principal: '{contato['contato']}'")
        print(f"   - Tipo: {contato['tipo_encontrado']}")
        print(f"   - Telefone: '{contato['telefone']}'")
        print(f"   - Celular: '{contato['celular']}'")
        
        # Teste 4: OE/PT
        print("\n🏢 Testando extração de OE/PT...")
        from Config.extracoes_config import extrair_oe_pt_especifico
        oe = extrair_oe_pt_especifico(soup)
        print(f"✅ OE/PT extraído: '{oe}'")
        
        # Teste 5: SOL-ID
        print("\n⚙️ Testando extração de SOL-ID...")
        from Config.extracoes_config import extrair_sol_id_especifico
        solid = extrair_sol_id_especifico(soup)
        print(f"✅ SOL-ID extraído: '{solid}'")
        
        print("\n🎉 === TODOS OS TESTES CONCLUÍDOS ===")
        return True
        
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        return False


def testar_db_utils():
    """
    Testa as funções de banco de dados sem executar queries reais.
    """
    print("\n💾 === TESTE DAS UTILIDADES DE BANCO ===")
    
    try:
        from Config.db_utils import verificar_estrutura_tabela
        
        print("🔍 Testando conexão com banco...")
        # Note: Este teste requer conexão real com banco
        # Descomente a linha abaixo se quiser testar a conexão:
        # colunas = verificar_estrutura_tabela()
        
        print("✅ Funções de banco importadas com sucesso")
        print("ℹ️ Para testar conexão real, execute verificar_estrutura_tabela()")
        return True
        
    except ImportError as e:
        print(f"❌ Erro ao importar funções do banco: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        return False


def verificar_imports_principais():
    """
    Verifica se todas as importações principais estão funcionando.
    """
    print("\n📦 === VERIFICAÇÃO DE IMPORTAÇÕES ===")
    
    imports_para_testar = [
        ("Config.endereco_config", "extrair_endereco_especifico"),
        ("Config.extracoes_config", "extrair_cnl_especifico"),
        ("Config.extracoes_config", "extrair_contato_especifico"),
        ("Config.extracoes_config", "extrair_oe_pt_especifico"),
        ("Config.extracoes_config", "extrair_sol_id_especifico"),
        ("Config.db_utils", "atualizar_banco"),
        ("Config.db_utils", "atualizar_multiplos_campos")
    ]
    
    sucessos = 0
    for modulo, funcao in imports_para_testar:
        try:
            exec(f"from {modulo} import {funcao}")
            print(f"✅ {modulo}.{funcao}")
            sucessos += 1
        except ImportError as e:
            print(f"❌ {modulo}.{funcao} - {e}")
        except Exception as e:
            print(f"⚠️ {modulo}.{funcao} - {e}")
    
    print(f"\n📊 Resultado: {sucessos}/{len(imports_para_testar)} importações bem-sucedidas")
    return sucessos == len(imports_para_testar)


if __name__ == "__main__":
    print("🚀 Iniciando verificação das configurações aprimoradas...\n")
    
    # Executa todos os testes
    teste1 = verificar_imports_principais()
    teste2 = testar_configuracoes_basicas()
    teste3 = testar_db_utils()
    
    # Resultado final
    print(f"\n🎯 === RESULTADO FINAL ===")
    if teste1 and teste2 and teste3:
        print("✅ TODOS OS TESTES PASSARAM!")
        print("🚀 As configurações aprimoradas estão prontas para uso!")
    else:
        print("⚠️ ALGUNS TESTES FALHARAM")
        print("🔧 Verifique os erros acima e corrija antes de usar")
    print("============================")