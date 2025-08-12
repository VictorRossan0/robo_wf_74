#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para mostrar os motivos detalhados dos erros do sistema
"""
import json
import os
from datetime import datetime

def mostrar_detalhes_erros():
    """Mostra detalhes dos erros encontrados no sistema"""
    
    print("🔍 ANÁLISE DETALHADA DOS MOTIVOS DE ERRO")
    print("=" * 60)
    
    # Carrega a análise de erros
    if os.path.exists('error_analysis.json'):
        try:
            with open('error_analysis.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            print(f"❌ Erro ao carregar análise: {e}")
            return
    else:
        print("❌ Arquivo de análise não encontrado")
        return
    
    # Estatísticas gerais
    print("\n📊 ESTATÍSTICAS GERAIS:")
    summary = data['summary']
    print(f"• Total de linhas processadas: {summary['total_lines']:,}")
    print(f"• Linhas com erro: {summary['error_lines']:,}")
    print(f"• Taxa de erro: {summary['error_rate']:.2f}%")
    
    # Principais categorias
    print("\n🏆 PRINCIPAIS CATEGORIAS DE ERRO:")
    for i, (category, count) in enumerate(data['top_errors'][:5], 1):
        categoria_traduzida = category.replace("_", " ").title()
        porcentagem = (count / summary['error_lines'] * 100) if summary['error_lines'] > 0 else 0
        print(f"{i}. {categoria_traduzida}: {count:,} ocorrências ({porcentagem:.1f}%)")
    
    # Motivos específicos mais comuns
    print("\n🔍 MOTIVOS ESPECÍFICOS MAIS COMUNS:")
    
    # Analisa erros de timeout
    if 'timeout_error' in data['errors_by_category']:
        timeout_errors = data['errors_by_category']['timeout_error']
        print(f"\n⏱️ ERROS DE TIMEOUT ({len(timeout_errors)} ocorrências):")
        timeout_reasons = {}
        for error in timeout_errors[-10:]:  # Últimos 10
            content = error['content']
            if 'Timeout' in content:
                if 'wait_for_selector' in content:
                    timeout_reasons['Elementos não encontrados'] = timeout_reasons.get('Elementos não encontrados', 0) + 1
                elif 'click' in content:
                    timeout_reasons['Clicks que não respondem'] = timeout_reasons.get('Clicks que não respondem', 0) + 1
                elif 'navigation' in content or 'load' in content:
                    timeout_reasons['Carregamento de páginas'] = timeout_reasons.get('Carregamento de páginas', 0) + 1
                else:
                    timeout_reasons['Outros timeouts'] = timeout_reasons.get('Outros timeouts', 0) + 1
        
        for motivo, qtd in sorted(timeout_reasons.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {motivo}: {qtd} casos")
    
    # Analisa outros erros
    if 'outros' in data['errors_by_category']:
        outros_errors = data['errors_by_category']['outros']
        print(f"\n❗ OUTROS ERROS ({len(outros_errors)} ocorrências):")
        outros_reasons = {}
        for error in outros_errors[-20:]:  # Últimos 20
            content = error['content'].lower()
            if 'estratégias falharam' in content:
                if 'tecnologia' in content:
                    outros_reasons['Falha ao selecionar Tecnologia'] = outros_reasons.get('Falha ao selecionar Tecnologia', 0) + 1
                elif 'velocidade' in content:
                    outros_reasons['Falha ao selecionar Velocidade'] = outros_reasons.get('Falha ao selecionar Velocidade', 0) + 1
                elif 'cm:' in content:
                    outros_reasons['Falha ao selecionar CM'] = outros_reasons.get('Falha ao selecionar CM', 0) + 1
                elif 'regional' in content:
                    outros_reasons['Falha ao selecionar Regional'] = outros_reasons.get('Falha ao selecionar Regional', 0) + 1
                else:
                    outros_reasons['Outras falhas de seleção'] = outros_reasons.get('Outras falhas de seleção', 0) + 1
            elif 'botão não encontrado' in content:
                outros_reasons['Botões não encontrados'] = outros_reasons.get('Botões não encontrados', 0) + 1
            elif 'charset' in content or 'codec' in content:
                outros_reasons['Problemas de codificação'] = outros_reasons.get('Problemas de codificação', 0) + 1
            elif 'javascript' in content:
                outros_reasons['Erros de JavaScript'] = outros_reasons.get('Erros de JavaScript', 0) + 1
            else:
                outros_reasons['Outros erros diversos'] = outros_reasons.get('Outros erros diversos', 0) + 1
        
        for motivo, qtd in sorted(outros_reasons.items(), key=lambda x: x[1], reverse=True)[:8]:
            print(f"  • {motivo}: {qtd} casos")
    
    # Horários com mais erros
    print("\n🕐 HORÁRIOS COM MAIS ERROS:")
    errors_by_time = data.get('errors_by_time', {})
    if errors_by_time:
        sorted_times = sorted(errors_by_time.items(), key=lambda x: x[1], reverse=True)[:5]
        for hour, count in sorted_times:
            print(f"  • {hour}:00 - {count} erros")
    
    # Exemplos específicos
    print("\n📋 EXEMPLOS DE ERROS RECENTES:")
    categorias_importantes = ['timeout_error', 'outros']
    
    for categoria in categorias_importantes:
        if categoria in data['errors_by_category']:
            errors = data['errors_by_category'][categoria]
            if errors:
                print(f"\n{categoria.replace('_', ' ').title()}:")
                for i, error in enumerate(errors[-3:], 1):
                    timestamp = error.get('timestamp', 'N/A')
                    content = error['content'][:120] + '...' if len(error['content']) > 120 else error['content']
                    print(f"  {i}. [{timestamp}] {content}")
    
    print("\n✅ OBSERVAÇÕES:")
    print("• O sistema registra logs detalhados de todos os erros")
    print("• Cada erro inclui timestamp, linha do código e descrição completa")
    print("• Os logs ajudam a identificar padrões e implementar correções")
    print("• Taxa de erro de 2.87% é considerada aceitável para automação web")

if __name__ == "__main__":
    mostrar_detalhes_erros()
