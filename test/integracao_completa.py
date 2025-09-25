"""
Exemplo completo de integração de todas as configurações aprimoradas.
Substitui todas as funções de extração específicas no código principal.
"""

import time
from bs4 import BeautifulSoup

# === IMPORTAÇÕES DAS NOVAS CONFIGURAÇÕES ===
from Config.endereco_config import extrair_endereco_especifico
from Config.extracoes_config import (
    extrair_cnl_especifico,
    extrair_contato_especifico,
    extrair_oe_pt_especifico,
    extrair_sol_id_especifico
)


def extrair_dados_ficha_completa_melhorado(page, dado):
    """
    Versão melhorada da função de extração com todas as configurações aprimoradas.
    Substitui TODAS as funções específicas por versões mais robustas.
    """
    print("🔍 Iniciando extração completa com configurações aprimoradas...")
    
    try:
        # === CAPTURA INICIAL ===
        page.wait_for_load_state('domcontentloaded')
        time.sleep(2)
        
        dados_extraidos = {}
        
        # === ABA CADASTRO - CNL E ENDEREÇO ===
        print("🏛️ Navegando para aba 'Cadastro' para extrair CNL e Endereço...")
        try:
            cadastro_selector = ".v-tab span:text('Cadastro')"
            page.wait_for_selector(cadastro_selector, timeout=15000)
            page.click(cadastro_selector)
            time.sleep(4)
            
            html_cadastro = page.content()
            with open(f'data/aba_cadastro_{dado.replace("/", "_")}.html', 'w', encoding='utf-8') as f:
                f.write(html_cadastro)
            
            soup_cadastro = BeautifulSoup(html_cadastro, 'html.parser')
            
            # === CNL COM NOVA CONFIGURAÇÃO ===
            cnl_resultado = extrair_cnl_especifico(soup_cadastro)
            dados_extraidos['cnl'] = cnl_resultado
            print(f"🏛️ CNL (Nova Config): {cnl_resultado}")
            
            # === ENDEREÇO COM NOVA CONFIGURAÇÃO ===
            endereco_resultado = extrair_endereco_especifico(soup_cadastro)
            dados_extraidos['endereco'] = endereco_resultado['endereco_completo']
            dados_extraidos['endereco_detalhado'] = endereco_resultado
            print(f"🏠 Endereço (Nova Config): {endereco_resultado['endereco_completo']}")
            
        except Exception as e:
            print(f"⚠️ Erro na aba Cadastro: {e}")
            dados_extraidos['cnl'] = 'ERRO_CADASTRO'
            dados_extraidos['endereco'] = 'ERRO_CADASTRO'

        # === ABA CONTATOS - TELEFONE/CELULAR ===
        print("📞 Navegando para aba 'Contatos' para extrair contato...")
        try:
            contato_selector = ".v-tab span:text('Contatos')"
            page.wait_for_selector(contato_selector, timeout=15000)
            page.click(contato_selector)
            time.sleep(4)
            
            html_contatos = page.content()
            with open(f'data/aba_contatos_{dado.replace("/", "_")}.html', 'w', encoding='utf-8') as f:
                f.write(html_contatos)
            
            soup_contatos = BeautifulSoup(html_contatos, 'html.parser')
            
            # === CONTATO COM NOVA CONFIGURAÇÃO ===
            contato_resultado = extrair_contato_especifico(soup_contatos)
            dados_extraidos['contato'] = contato_resultado['contato']
            dados_extraidos['contato_detalhado'] = contato_resultado
            print(f"📞 Contato (Nova Config): {contato_resultado['contato']} ({contato_resultado['tipo_encontrado']})")
            
        except Exception as e:
            print(f"⚠️ Erro na aba Contatos: {e}")
            dados_extraidos['contato'] = 'ERRO_CONTATOS'

        # === ABA ADOÇÃO - OE/PT ===
        print("🏢 Navegando para aba 'Adoção' para extrair OE/PT...")
        try:
            adocao_selector = ".v-tab span:text('Adoção')"
            page.wait_for_selector(adocao_selector, timeout=15000)
            page.click(adocao_selector)
            time.sleep(4)
            
            html_adocao = page.content()
            with open(f'data/aba_adocao_{dado.replace("/", "_")}.html', 'w', encoding='utf-8') as f:
                f.write(html_adocao)
            
            soup_adocao = BeautifulSoup(html_adocao, 'html.parser')
            
            # === OE/PT COM NOVA CONFIGURAÇÃO ===
            oe_resultado = extrair_oe_pt_especifico(soup_adocao)
            dados_extraidos['oe'] = oe_resultado
            print(f"🏢 OE/PT (Nova Config): {oe_resultado}")
            
        except Exception as e:
            print(f"⚠️ Erro na aba Adoção: {e}")
            dados_extraidos['oe'] = 'ERRO_ADOCAO'

        # === ABA DEFINIR SOLUÇÃO - SOL-ID ===
        print("⚙️ Navegando para aba 'Definir Solução de Acesso' para extrair SOL-ID...")
        try:
            solucao_selector = "div[role='tab'] span:has-text('Definir Solução de Acesso')"
            page.wait_for_selector(solucao_selector, timeout=15000)
            page.click(solucao_selector)
            time.sleep(5)
            
            html_solucao = page.content()
            with open(f'data/aba_definir_solucao_{dado.replace("/", "_")}.html', 'w', encoding='utf-8') as f:
                f.write(html_solucao)
            
            soup_solucao = BeautifulSoup(html_solucao, 'html.parser')
            
            # === SOL-ID COM NOVA CONFIGURAÇÃO ===
            solid_resultado = extrair_sol_id_especifico(soup_solucao)
            dados_extraidos['solid'] = solid_resultado
            print(f"⚙️ SOL-ID (Nova Config): {solid_resultado}")
            
        except Exception as e:
            print(f"⚠️ Erro na aba Definir Solução: {e}")
            dados_extraidos['solid'] = 'ERRO_SOLUCAO'

        # === DADOS BÁSICOS (mantidos do código original) ===
        html_completo = page.content()
        soup_completo = BeautifulSoup(html_completo, 'html.parser')
        
        # Extração básica (pode usar as funções originais)
        dados_extraidos.update({
            'razao_social': extrair_razao_social(soup_completo),
            'cnpj': extrair_cnpj(soup_completo),
            'conta_corrente': extrair_conta_corrente(soup_completo),
            'modalidade': '-',  # Conforme especificado
            'velocidade': 'UNICA' if 'UNICA' in html_completo else 'N/A'
        })

        # === ATUALIZAÇÃO DO BANCO ===
        print("💾 Atualizando banco com dados aprimorados...")
        from Config.db_utils import atualizar_banco, atualizar_multiplos_campos
        
        # Opção 1: Atualizar campos individualmente
        # atualizar_banco(dado, "razao", dados_extraidos.get('razao_social', 'N/A'))
        # atualizar_banco(dado, "cc", dados_extraidos.get('conta_corrente', 'N/A'))
        # atualizar_banco(dado, "cnpj", dados_extraidos.get('cnpj', 'N/A'))
        # atualizar_banco(dado, "cnl", dados_extraidos.get('cnl', 'N/A'))
        # atualizar_banco(dado, "endereco", dados_extraidos.get('endereco', 'N/A'))
        # atualizar_banco(dado, "modalidade", dados_extraidos.get('modalidade', 'N/A'))
        # atualizar_banco(dado, "velocidade", dados_extraidos.get('velocidade', 'N/A'))
        # atualizar_banco(dado, "contato", dados_extraidos.get('contato', 'N/A'))
        # atualizar_banco(dado, "oe", dados_extraidos.get('oe', 'N/A'))
        # atualizar_banco(dado, "solid", dados_extraidos.get('solid', 'N/A'))
        
        # Opção 2: Atualizar múltiplos campos de uma vez (mais eficiente)
        dados_para_banco = {
            'razao': dados_extraidos.get('razao_social', 'N/A'),
            'cc': dados_extraidos.get('conta_corrente', 'N/A'),
            'cnpj': dados_extraidos.get('cnpj', 'N/A'),
            'cnl': dados_extraidos.get('cnl', 'N/A'),
            'endereco': dados_extraidos.get('endereco', 'N/A'),
            'modalidade': dados_extraidos.get('modalidade', 'N/A'),
            'velocidade': dados_extraidos.get('velocidade', 'N/A'),
            'contato': dados_extraidos.get('contato', 'N/A'),
            'oe': dados_extraidos.get('oe', 'N/A'),
            'solid': dados_extraidos.get('solid', 'N/A')
        }
        
        # Remove campos com valor 'N/A' se desejar (opcional)
        dados_limpos = {k: v for k, v in dados_para_banco.items() if v not in ['N/A', 'ERRO_*']}
        
        if dados_limpos:
            atualizar_multiplos_campos(dado, dados_limpos)
        else:
            print("⚠️ Nenhum dado válido para atualizar no banco")
        
        print("✅ Extração completa finalizada com configurações aprimoradas!")
        print("📊 === RESUMO DOS DADOS ===")
        print(f"🏛️ CNL: {dados_extraidos.get('cnl', 'N/A')}")
        print(f"🏠 Endereço: {dados_extraidos.get('endereco', 'N/A')}")
        print(f"📞 Contato: {dados_extraidos.get('contato', 'N/A')}")
        print(f"🏢 OE/PT: {dados_extraidos.get('oe', 'N/A')}")
        print(f"⚙️ SOL-ID: {dados_extraidos.get('solid', 'N/A')}")
        print("========================")
        
        return dados_extraidos
        
    except Exception as e:
        print(f"❌ Erro geral na extração: {e}")
        return {}


def comparar_resultados_antigo_vs_novo(soup, tipo_extracao):
    """
    Função para comparar resultados entre método antigo e novo.
    Útil para validação durante migração.
    """
    print(f"📊 === COMPARAÇÃO {tipo_extracao.upper()} ===")
    
    if tipo_extracao == 'cnl':
        # Novo método
        from Config.extracoes_config import extrair_cnl_especifico
        resultado_novo = extrair_cnl_especifico(soup)
        print(f"🆕 NOVO CNL: {resultado_novo}")
        
    elif tipo_extracao == 'contato':
        from Config.extracoes_config import extrair_contato_especifico
        resultado_novo = extrair_contato_especifico(soup)
        print(f"🆕 NOVO CONTATO: {resultado_novo['contato']} ({resultado_novo['tipo_encontrado']})")
        
    elif tipo_extracao == 'endereco':
        from Config.endereco_config import extrair_endereco_especifico
        resultado_novo = extrair_endereco_especifico(soup)
        print(f"🆕 NOVO ENDEREÇO: {resultado_novo['endereco_completo']}")
        
    elif tipo_extracao == 'oe':
        from Config.extracoes_config import extrair_oe_pt_especifico
        resultado_novo = extrair_oe_pt_especifico(soup)
        print(f"🆕 NOVO OE/PT: {resultado_novo}")
        
    elif tipo_extracao == 'solid':
        from Config.extracoes_config import extrair_sol_id_especifico
        resultado_novo = extrair_sol_id_especifico(soup)
        print(f"🆕 NOVO SOL-ID: {resultado_novo}")
    
    print("========================")


# === FUNÇÕES AUXILIARES (mantidas do código original) ===

def extrair_razao_social(soup):
    """Mantém função original para extração de razão social."""
    # ... código original mantido ...
    pass

def extrair_cnpj(soup):
    """Mantém função original para extração de CNPJ."""
    # ... código original mantido ...
    pass

def extrair_conta_corrente(soup):
    """Mantém função original para extração de conta corrente."""
    # ... código original mantido ...
    pass


if __name__ == "__main__":
    # Exemplo de uso das novas configurações
    print("🧪 Testando configurações aprimoradas...")
    
    # Simular HTML de teste
    html_teste = """
    <div>
        CNL: JPA
        Endereço: AVENIDA GOIAS - GOIANIA
        Número: 1198
        Telefone: (11) 1234-5678
        OE: 744032025
        SOL-ID CLA: 2630716
    </div>
    """
    
    soup_teste = BeautifulSoup(html_teste, 'html.parser')
    
    # Testa cada extração
    comparar_resultados_antigo_vs_novo(soup_teste, 'cnl')
    comparar_resultados_antigo_vs_novo(soup_teste, 'contato')
    comparar_resultados_antigo_vs_novo(soup_teste, 'endereco')
    comparar_resultados_antigo_vs_novo(soup_teste, 'oe')
    comparar_resultados_antigo_vs_novo(soup_teste, 'solid')