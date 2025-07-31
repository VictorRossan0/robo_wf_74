#!/usr/bin/env python3
"""
Script para corrigir todos os emojis Unicode nos arquivos Python
que causam UnicodeEncodeError no Windows
"""

import os
import re
import glob

# Mapeamento de emojis para texto equivalente
EMOJI_REPLACEMENTS = {
    "[CARREGANDO]": "[CARREGANDO]",
    "[ERRO]": "[ERRO]",
    "[FIM]": "[FIM]",
    "[INICIO]": "[INICIO]",
    "[SUCESSO]": "[SUCESSO]",
    "[AVISO]": "[AVISO]",
    "[PARADA]": "[PARADA]",
    "[ALERTA]": "[ALERTA]",
    "[LOGIN]": "[LOGIN]",
    "[RELATORIO]": "[RELATORIO]",
    "[CRESCIMENTO]": "[CRESCIMENTO]",
    "[DECLINIO]": "[DECLINIO]",
    "[SALVAR]": "[SALVAR]",
    "[COMPUTADOR]": "[COMPUTADOR]",
    "[BUSCAR]": "[BUSCAR]",
    "[NOTA]": "[NOTA]",
    "[ESTRELA]": "[ESTRELA]",
    "[ALVO]": "[ALVO]",
    "[CELEBRACAO]": "[CELEBRACAO]",
    "[TEMPO]": "[TEMPO]",
    "[DESTAQUE]": "[DESTAQUE]",
    "[IDEIA]": "[IDEIA]",
    "[CONFIG]": "[CONFIG]",
    "[CONFIGURAR]": "[CONFIGURAR]",
    "[ANUNCIO]": "[ANUNCIO]",
    "[INFO]": "[INFO]",
    "[LIMPEZA]": "[LIMPEZA]",
    "[TIMEOUT]": "[TIMEOUT]",
    "[FESTA]": "[FESTA]",
    "[CIRCO]": "[CIRCO]",
    "[TEATRO]": "[TEATRO]",
    "[ARTE]": "[ARTE]",
    "[FILME]": "[FILME]",
    "[MUSICA]": "[MUSICA]",
    "[MICROFONE]": "[MICROFONE]",
    "[FONE]": "[FONE]",
    "[PARTITURA]": "[PARTITURA]",
    "[PIANO]": "[PIANO]",
    "[TROMPETE]": "[TROMPETE]",
    "[VIOLINO]": "[VIOLINO]",
    "[BATERIA]": "[BATERIA]",
    "[GUITARRA]": "[GUITARRA]",
    "[SAXOFONE]": "[SAXOFONE]",
    "[BANJO]": "[BANJO]"
}

def corrigir_arquivo(caminho_arquivo):
    """Corrige emojis em um arquivo específico"""
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as f:
            conteudo = f.read()
        
        conteudo_original = conteudo
        alteracoes = 0
        
        # Substitui cada emoji
        for emoji, substituto in EMOJI_REPLACEMENTS.items():
            if emoji in conteudo:
                conteudo = conteudo.replace(emoji, substituto)
                alteracoes += 1
        
        # Se houve alterações, salva o arquivo
        if conteudo != conteudo_original:
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.write(conteudo)
            print(f"OK Corrigido: {caminho_arquivo} ({alteracoes} emojis substituídos)")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"✗ Erro ao processar {caminho_arquivo}: {e}")
        return False

def main():
    """Função principal"""
    print("Iniciando correção de emojis Unicode...")
    
    # Encontra todos os arquivos Python no projeto
    arquivos_python = glob.glob("**/*.py", recursive=True)
    
    arquivos_corrigidos = 0
    total_arquivos = len(arquivos_python)
    
    for arquivo in arquivos_python:
        if corrigir_arquivo(arquivo):
            arquivos_corrigidos += 1
    
    print(f"\nResumo:")
    print(f"- Total de arquivos Python analisados: {total_arquivos}")
    print(f"- Arquivos corrigidos: {arquivos_corrigidos}")
    print(f"- Arquivos sem alterações: {total_arquivos - arquivos_corrigidos}")
    
    if arquivos_corrigidos > 0:
        print("\n[SUCESSO] Correção de emojis concluída!")
    else:
        print("\n[INFO] Nenhum emoji encontrado para correção.")

if __name__ == "__main__":
    main()
