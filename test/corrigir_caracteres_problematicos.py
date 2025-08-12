#!/usr/bin/env python3
"""
Script específico para corrigir os caracteres Unicode problemáticos encontrados no log
"""

import os
"""
Script para corrigir automaticamente todos os problemas de charset em logs de erro
"""
import os
import re
import glob

def fix_logging_errors_in_file(file_path: str) -> bool:
    """Corrige problemas de charset em logs de erro em um arquivo"""
    
    try:
        # Lê o arquivo
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        original_content = content
        
        # Pattern para encontrar logging.error com {e}
        pattern = r'logging\.error\(f"([^"]*)\{e\}([^"]*)"\)'
        
        def replace_logging_error(match):
            prefix = match.group(1)
            suffix = match.group(2)
            # Substitui {e} por uma versão safe
            return f'logging.error(f"{prefix}{{str(e).encode('ascii', 'ignore').decode('ascii')}}{suffix}")'
        
        # Aplica a correção
        content = re.sub(pattern, replace_logging_error, content)
        
        # Pattern para outros casos com {e} no final
        pattern2 = r'logging\.error\(f"([^"]*)\{e\}"\)'
        
        def replace_logging_error2(match):
            prefix = match.group(1)
            return f'logging.error(f"{prefix}{{str(e).encode('ascii', 'ignore').decode('ascii')}}")'
        
        content = re.sub(pattern2, replace_logging_error2, content)
        
        # Se houve mudanças, salva o arquivo
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"OK Corrigido: {file_path}")
            return True
        else:
            print(f"- OK: {file_path}")
            return False
            
    except Exception as e:
        print(f"ERRO ao processar {file_path}: {e}")
        return False

def fix_all_logging_errors():
    """Corrige todos os problemas de logging em arquivos Python"""
    
    # Encontra todos os arquivos .py no projeto
    python_files = glob.glob("**/*.py", recursive=True)
    
    print(f"CORRIGINDO PROBLEMAS DE CHARSET EM LOGS")
    print("=" * 60)
    print(f"Encontrados {len(python_files)} arquivos Python")
    print("=" * 60)
    
    fixed_count = 0
    total_count = len(python_files)
    
    for file_path in python_files:
        # Pula arquivos de cache e venv
        if any(skip in file_path for skip in ['__pycache__', '.venv', 'venv', '.git']):
            continue
            
        if fix_logging_errors_in_file(file_path):
            fixed_count += 1
    
    print("=" * 60)
    print(f"RESUMO:")
    print(f"• Total de arquivos verificados: {total_count}")
    print(f"• Arquivos corrigidos: {fixed_count}")
    print(f"• Arquivos já corretos: {total_count - fixed_count}")
    
    if fixed_count > 0:
        print(f"Correção concluída! {fixed_count} arquivos foram corrigidos.")
    else:
        print("Todos os arquivos já estavam corretos!")

if __name__ == "__main__":
    print("INICIANDO CORREÇÃO DE CHARSET EM LOGS DE ERRO")
    print("=" * 60)
    fix_all_logging_errors()
    print("
Correção finalizada!")
    print("Execute novamente o teste para verificar se o problema foi resolvido.")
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
