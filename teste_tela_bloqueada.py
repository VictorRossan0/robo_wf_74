#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🧪 TESTE DE EXECUÇÃO COM TELA BLOQUEADA
"""

import time
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('teste_bloqueado.log'),
        logging.StreamHandler()
    ]
)

def main():
    print("🧪 TESTE DE EXECUÇÃO COM TELA BLOQUEADA")
    print("="*50)
    print("📋 INSTRUÇÕES:")
    print("1. Execute este script")
    print("2. Quando aparecer a mensagem, bloqueie a tela (Win+L)")
    print("3. Aguarde 2 minutos")
    print("4. Desbloqueie e verifique se continuou executando")
    print("="*50)
    
    input("Pressione ENTER para iniciar o teste...")
    
    print("\n🔒 AGORA BLOQUEIE A TELA (Win+L)!")
    print("⏰ O teste durará 2 minutos...")
    
    inicio = datetime.now()
    
    for i in range(12):  # 12 ciclos de 10 segundos = 2 minutos
        time.sleep(10)
        agora = datetime.now()
        tempo_decorrido = agora - inicio
        
        mensagem = f"✅ Ciclo {i+1}/12 - {tempo_decorrido.seconds}s - Executando com tela bloqueada"
        print(mensagem)
        logging.info(mensagem)
    
    print("\n🎉 TESTE CONCLUÍDO COM SUCESSO!")
    print("✅ O sistema pode executar mesmo com tela bloqueada")
    print("📁 Log salvo em: teste_bloqueado.log")

if __name__ == "__main__":
    main()
