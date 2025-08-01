"""
📝 DOCUMENTAÇÃO: Observações (obs) do Sistema Robô WF 74

Este documento lista todas as observações que o sistema pode salvar na coluna 'obs'
"""

# =====================================
# OBSERVAÇÕES GERADAS PELO SISTEMA
# =====================================

OBSERVACOES_SISTEMA = {
    
    # 🚫 VALIDAÇÕES E FILTROS
    "WF já antigo prosseguir para o próximo": {
        "quando": "Quando o registro tem mais de 2 dias de criação",
        "acao": "Pula para o próximo registro",
        "tipo": "filtro_temporal"
    },
    
    "Faltando dado": {
        "quando": "Quando algum campo obrigatório está vazio (designacao, solid, oe, modalidade, razao, cliente, cnpj, cc, contato, endereco)",
        "acao": "Pula para o próximo registro",
        "tipo": "validacao_dados"
    },
    
    "Não necessita de WF - Não é Internet, Banda Larga, Sdwan, ou Vipline": {
        "quando": "Quando o serviço não é adequado para WF",
        "acao": "Pula para o próximo registro",
        "tipo": "filtro_servico"
    },
    
    "Não necessita de WF - Feito um único WF": {
        "quando": "Cliente CREFISA com serviço SDWAN TERCEIRO (caso especial)",
        "acao": "Pula para o próximo registro",
        "tipo": "regra_especial"
    },
    
    # ❌ ERROS TÉCNICOS
    "Regional não determinada": {
        "quando": "Quando não consegue determinar a regional correta",
        "acao": "Para o processamento do registro",
        "tipo": "erro_regional"
    },
    
    "Elemento de seleção de regional não encontrado": {
        "quando": "Quando não encontra o elemento de seleção de regional na página",
        "acao": "Para o processamento do registro",
        "tipo": "erro_interface"
    },
    
    "Erro durante a execução da pesquisa": {
        "quando": "Quando falha ao executar a pesquisa no sistema",
        "acao": "Para o processamento do registro",
        "tipo": "erro_pesquisa"
    },
    
    "Alerta inesperado detectado": {
        "quando": "Quando detecta um alerta não previsto durante o processamento",
        "acao": "Para o processamento do registro",
        "tipo": "erro_alerta"
    },
    
    "Alerta não previsto": {
        "quando": "Quando ocorre qualquer erro inesperado durante a execução",
        "acao": "Para o processamento do registro",
        "tipo": "erro_geral"
    },
    
    # ✅ SUCESSO
    "Pré Ativação e Ativação completa finalizada": {
        "quando": "Quando todo o processo é executado com sucesso (pré-ativação + ativação)",
        "acao": "Registro processado completamente",
        "tipo": "sucesso_completo"
    },
    
    # 📊 OBSERVAÇÕES DO BANCO (para referência)
    "Ativação finalizado": {
        "quando": "Quando encontra projeto já finalizado no sistema",
        "acao": "Pula para o próximo",
        "tipo": "status_projeto"
    },
    
    "Ativação cancelada": {
        "quando": "Quando encontra projeto cancelado no sistema",
        "acao": "Pula para o próximo",
        "tipo": "status_projeto"
    }
}

def listar_observacoes():
    """Lista todas as observações possíveis organizadas por categoria"""
    print("📝 OBSERVAÇÕES QUE O SISTEMA PODE GERAR")
    print("=" * 60)
    
    categorias = {
        "filtro_temporal": "🕒 FILTROS TEMPORAIS",
        "validacao_dados": "📋 VALIDAÇÃO DE DADOS", 
        "filtro_servico": "🔧 FILTROS DE SERVIÇO",
        "regra_especial": "⭐ REGRAS ESPECIAIS",
        "erro_regional": "🌍 ERROS DE REGIONAL",
        "erro_interface": "🖥️  ERROS DE INTERFACE",
        "erro_pesquisa": "🔍 ERROS DE PESQUISA",
        "erro_alerta": "⚠️  ERROS DE ALERTA",
        "erro_geral": "❌ ERROS GERAIS",
        "sucesso_completo": "✅ PROCESSOS CONCLUÍDOS",
        "status_projeto": "📊 STATUS DE PROJETO"
    }
    
    for tipo, titulo in categorias.items():
        obs_categoria = [obs for obs, info in OBSERVACOES_SISTEMA.items() if info["tipo"] == tipo]
        if obs_categoria:
            print(f"\n{titulo}")
            print("-" * 40)
            for obs in obs_categoria:
                info = OBSERVACOES_SISTEMA[obs]
                print(f"  • {obs}")
                print(f"    ↳ {info['quando']}")
                print(f"    ↳ Ação: {info['acao']}")

if __name__ == "__main__":
    listar_observacoes()
