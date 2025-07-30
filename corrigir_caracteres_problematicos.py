#!/usr/bin/env python3
"""
Script específico para corrigir os caracteres Unicode problemáticos encontrados no log
"""

import os
import re
import glob

# Caracteres problemáticos específicos encontrados no log
CARACTERES_PROBLEMATICOS = {
    "[AGUARDO]": "[AGUARDO]",  # \u23f3
    "->": "->",          # \u2192  
    "->": "->",          # Variação da seta
    "[LISTA]": "[LISTA]"     # \U0001f4cb
}

def corrigir_arquivo(caminho_arquivo):
    """Corrige caracteres problemáticos em um arquivo específico"""
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        conteudo_original = conteudo
        alteracoes = 0
        
        # Substitui cada caractere problemático
        for caractere, substituto in CARACTERES_PROBLEMATICOS.items():
            if caractere in conteudo:
                conteudo = conteudo.replace(caractere, substituto)
                alteracoes += 1
                print(f"    - Substituído '{caractere}' por '{substituto}'")
        
        # Se houve alterações, salva o arquivo
        if conteudo != conteudo_original:
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.write(conteudo)
            print(f"[SUCESSO] Corrigido: {caminho_arquivo} ({alteracoes} caracteres substituídos)")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"[ERRO] Erro ao processar {caminho_arquivo}: {e}")
        return False

def main():
    """Função principal"""
    print("=== CORREÇÃO DE CARACTERES UNICODE PROBLEMÁTICOS ===")
    print("Caracteres que serão corrigidos:")
    for char, sub in CARACTERES_PROBLEMATICOS.items():
        print(f"  '{char}' -> '{sub}'")
    print()
    
    # Encontra todos os arquivos Python no projeto
    arquivos_python = glob.glob("**/*.py", recursive=True)
    
    arquivos_corrigidos = 0
    total_arquivos = len(arquivos_python)
    
    for arquivo in arquivos_python:
        if corrigir_arquivo(arquivo):
            arquivos_corrigidos += 1
    
    print(f"\n=== RESUMO ===")
    print(f"- Total de arquivos Python analisados: {total_arquivos}")
    print(f"- Arquivos corrigidos: {arquivos_corrigidos}")
    print(f"- Arquivos sem alterações: {total_arquivos - arquivos_corrigidos}")
    
    if arquivos_corrigidos > 0:
        print("\n[SUCESSO] Correção de caracteres problemáticos concluída!")
    else:
        print("\n[INFO] Nenhum caractere problemático encontrado.")

if __name__ == "__main__":
    main()
