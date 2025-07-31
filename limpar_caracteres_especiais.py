"""
Script para remover caracteres especiais/emojis problemáticos de todos os arquivos Python
"""
import os
import re
import glob
from typing import Dict

def clean_special_characters_from_file(file_path: str) -> bool:
    """Remove caracteres especiais problemáticos de um arquivo"""
    
    # Mapeamento de caracteres problemáticos para versões seguras
    char_replacements = {
        '->': '->', 
        'OK': 'OK',
        '[SUCESSO]': '[SUCESSO]',
        '[ERRO]': '[ERRO]',
        '[AVISO]': '[AVISO]',
        '[DICA]': '[DICA]',
        '[CORRECAO]': '[CORRECAO]',
        '[TEMPO]': '[TEMPO]',
        '[SISTEMA]': '[SISTEMA]',
        '[INICIO]': '[INICIO]',
        '[RELATORIO]': '[RELATORIO]',
        '[RAPIDO]': '[RAPIDO]',
        '[SUCESSO]': '[SUCESSO]',
        '[TEMPO]': '[TEMPO]',
        '[ESTATISTICAS]': '[ESTATISTICAS]',
        '[ANALISE]': '[ANALISE]',
        '[DESTAQUE]': '[DESTAQUE]',
        '[OBJETIVO]': '[OBJETIVO]',
        '[AGUARDE]': '[AGUARDE]'
    }
    
    try:
        # Lê o arquivo
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        original_content = content
        
        # Substitui cada caractere problemático
        for emoji, replacement in char_replacements.items():
            content = content.replace(emoji, replacement)
        
        # Se houve mudanças, salva o arquivo
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"OK Arquivo limpo: {file_path}")
            return True
        else:
            print(f"- Arquivo OK: {file_path}")
            return False
            
    except Exception as e:
        print(f"ERRO ao processar {file_path}: {e}")
        return False

def clean_all_python_files():
    """Limpa todos os arquivos Python no projeto"""
    
    # Encontra todos os arquivos .py no projeto
    python_files = glob.glob("**/*.py", recursive=True)
    
    print(f"Encontrados {len(python_files)} arquivos Python")
    print("=" * 60)
    
    cleaned_count = 0
    total_count = len(python_files)
    
    for file_path in python_files:
        # Pula arquivos de cache e venv
        if any(skip in file_path for skip in ['__pycache__', '.venv', 'venv', '.git']):
            continue
            
        if clean_special_characters_from_file(file_path):
            cleaned_count += 1
    
    print("=" * 60)
    print(f"RESUMO:")
    print(f"• Total de arquivos verificados: {total_count}")
    print(f"• Arquivos que precisaram de limpeza: {cleaned_count}")
    print(f"• Arquivos já limpos: {total_count - cleaned_count}")
    
    if cleaned_count > 0:
        print(f"Limpeza concluída! {cleaned_count} arquivos foram corrigidos.")
    else:
        print("Todos os arquivos já estavam limpos!")

if __name__ == "__main__":
    print("INICIANDO LIMPEZA DE CARACTERES ESPECIAIS")
    print("=" * 60)
    clean_all_python_files()
    print("\nLimpeza finalizada! Execute o sistema novamente para testar.")
