#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para exibir a estrutura organizada do projeto
"""

import os

def mostrar_estrutura():
    """Mostra a estrutura organizada do projeto"""
    
    print("🗂️  ESTRUTURA ORGANIZADA DO PROJETO ROBÔ WF 74")
    print("=" * 60)
    
    # Estrutura principal
    estrutura = {
        "📁 Execucao/": "Módulos principais de execução",
        "📁 Config/": "Configurações do sistema",
        "📁 Models/": "Modelos de IA para CAPTCHA",
        "📁 Utils/": "Utilitários gerais",
        "📁 IA/": "Sistema de Inteligência Artificial",
        "📁 Database/": "Modelos treinados",
        "📁 test/": "🧪 Testes e scripts auxiliares",
        "📁 doc/": "📚 Documentação técnica",
        "📁 data/": "Dados de entrada",
        "📁 log/": "Arquivos de log",
        "📄 main.py": "Arquivo principal de execução",
        "📄 README.md": "Documentação principal"
    }
    
    for item, descricao in estrutura.items():
        print(f"{item:<20} {descricao}")
    
    print("\n" + "=" * 60)
    
    # Contagens
    test_dir = "test"
    doc_dir = "doc"
    
    if os.path.exists(test_dir):
        test_files = [f for f in os.listdir(test_dir) if f.endswith('.py')]
        print(f"🧪 test/: {len(test_files)} arquivos Python organizados")
        
        # Categorias de teste
        categorias = {
            'teste_': 'Testes específicos',
            'testar_': 'Scripts de validação',
            'monitor_': 'Monitoramento',
            'verificar_': 'Verificação',
            'corrigir_': 'Correção',
            'debug_': 'Debug'
        }
        
        for prefixo, desc in categorias.items():
            count = len([f for f in test_files if f.startswith(prefixo)])
            if count > 0:
                print(f"   • {desc}: {count} arquivos")
    
    if os.path.exists(doc_dir):
        doc_files = [f for f in os.listdir(doc_dir) if f.endswith('.md')]
        py_files = [f for f in os.listdir(doc_dir) if f.endswith('.py')]
        print(f"📚 doc/: {len(doc_files)} guias MD + {len(py_files)} scripts")
        
        # Tipos de documentação
        tipos_doc = {
            'IMPLEMENTACAO': 'Implementações',
            'RELATORIO': 'Relatórios',
            'GUIA': 'Guias',
            'FUNCIONALIDADE': 'Funcionalidades',
            'CONFIGURAR': 'Configuração'
        }
        
        for prefixo, desc in tipos_doc.items():
            count = len([f for f in doc_files if prefixo in f])
            if count > 0:
                print(f"   • {desc}: {count} documentos")
    
    print("\n✅ BENEFÍCIOS DA ORGANIZAÇÃO:")
    print("• Separação clara entre código principal e auxiliar")
    print("• Documentação centralizada e indexada")
    print("• Testes organizados por categoria")
    print("• Facilita manutenção e colaboração")
    print("• Estrutura mais profissional")
    
    print("\n📖 PRÓXIMOS PASSOS:")
    print("• Execute: cd test && python executar_testes.py")
    print("• Consulte: cd doc && README.md")
    print("• Monitore: cd test && python monitor_erros.py")

if __name__ == "__main__":
    mostrar_estrutura()
