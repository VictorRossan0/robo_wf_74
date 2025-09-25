"""
Exemplo de integração da nova configuração de endereço
no código existente de extração de ficha técnica.
"""

# Importar a nova configuração
from Config.endereco_config import extrair_endereco_especifico

def exemplo_integracao_endereco_melhorado(page, dado):
    """
    Exemplo de como integrar a nova configuração de endereço
    na função de extração existente.
    """
    import time
    from bs4 import BeautifulSoup
    
    print("🏠 === INTEGRAÇÃO DA NOVA CONFIGURAÇÃO DE ENDEREÇO ===")
    
    try:
        # === ABA CADASTRO - Navegação (código existente mantido) ===
        print("🏛️ Navegando para aba 'Cadastro' para extrair endereço...")
        cadastro_selector = ".v-tab span:text('Cadastro')"
        page.wait_for_selector(cadastro_selector, timeout=15000)
        page.click(cadastro_selector)
        time.sleep(4)
        
        html_cadastro = page.content()
        
        # Salva HTML para debug (mantido)
        with open(f'data/aba_cadastro_{dado.replace("/", "_")}.html', 'w', encoding='utf-8') as f:
            f.write(html_cadastro)
        print(f"💾 HTML da aba Cadastro salvo")
        
        # === NOVA CONFIGURAÇÃO APLICADA AQUI ===
        soup_cadastro = BeautifulSoup(html_cadastro, 'html.parser')
        
        # USA A NOVA FUNÇÃO MELHORADA
        endereco_resultado = extrair_endereco_especifico(soup_cadastro)
        
        # Log do resultado
        print("🏠 === RESULTADO DA EXTRAÇÃO ===")
        print(f"📍 Endereço completo: {endereco_resultado['endereco_completo']}")
        print(f"🏠 Logradouro: {endereco_resultado['endereco']}")
        print(f"🔢 Número: {endereco_resultado['numero']}")
        print(f"🏢 Complemento: {endereco_resultado['complemento']}")
        print(f"🌆 Bairro: {endereco_resultado['bairro']}")
        print(f"🏙️ Cidade: {endereco_resultado['cidade']}")
        print(f"🗺️ UF: {endereco_resultado['uf']}")
        print(f"📮 CEP: {endereco_resultado['cep']}")
        
        # === ATUALIZAÇÃO DOS DADOS (compatível com código existente) ===
        dados_extraidos = {}
        
        # Endereço principal para o banco
        dados_extraidos['endereco'] = endereco_resultado['endereco_completo']
        
        # Dados detalhados para uso futuro se necessário
        dados_extraidos['endereco_detalhado'] = endereco_resultado
        
        # === ATUALIZAÇÃO DO BANCO (código existente mantido) ===
        from Config.db_utils import atualizar_banco
        
        # Atualiza o banco com o endereço completo
        atualizar_banco(dado, "endereco", dados_extraidos['endereco'])
        
        print("✅ Endereço extraído e salvo com nova configuração!")
        return dados_extraidos
        
    except Exception as e:
        print(f"❌ Erro na integração da nova configuração: {e}")
        # Fallback para método original se necessário
        return {'endereco': 'ERRO_NOVA_CONFIG', 'endereco_detalhado': {}}


def exemplo_comparacao_resultados(soup_cadastro):
    """
    Exemplo de comparação entre método antigo e novo
    para validação de melhorias.
    """
    print("📊 === COMPARAÇÃO DE MÉTODOS ===")
    
    # Nova configuração
    from Config.endereco_config import extrair_endereco_especifico
    resultado_novo = extrair_endereco_especifico(soup_cadastro)
    
    print(f"🆕 NOVO: {resultado_novo['endereco_completo']}")
    
    # Se quiser comparar com método antigo, descomente abaixo:
    # resultado_antigo = extrair_endereco_especifico_antigo(soup_cadastro)  
    # print(f"🔄 ANTIGO: {resultado_antigo}")
    
    # Validações de qualidade
    componentes_encontrados = sum(1 for v in resultado_novo.values() if v != '-')
    print(f"📈 Componentes extraídos: {componentes_encontrados}/8")
    
    # Verifica completude mínima (endereço + UF)
    minimo_valido = (resultado_novo['endereco'] != '-' and 
                    resultado_novo['uf'] != '-')
    print(f"✅ Qualidade mínima: {'APROVADO' if minimo_valido else 'REPROVADO'}")
    
    return resultado_novo


def exemplo_uso_completo():
    """
    Exemplo de uso completo da nova configuração.
    """
    # Simulação de HTML de exemplo
    html_exemplo = """
    <div>
        <div>Endereço: AVENIDA GOIAS - GOIANIA</div>
        <div>Número: 1198</div>
        <div>Complemento: SALA 301</div>
        <div>Bairro: CENTRO</div>
        <div>Cidade: GOIANIA</div>
        <div>UF: GO</div>
        <div>CEP: 74766050</div>
    </div>
    """
    
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html_exemplo, 'html.parser')
    
    # Usa a nova configuração
    from Config.endereco_config import EnderecoExtractor
    
    extractor = EnderecoExtractor()
    resultado = extractor.extrair_endereco_especifico(soup)
    
    print("🧪 === TESTE COMPLETO ===")
    print(f"Resultado: {resultado}")
    
    return resultado


if __name__ == "__main__":
    # Executa exemplo de teste
    resultado_teste = exemplo_uso_completo()
    print(f"Final: {resultado_teste['endereco_completo']}")