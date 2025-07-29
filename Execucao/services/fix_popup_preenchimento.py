# Script para corrigir a função proximo_status no preenchimento.py

# Este script substitui a seção problemática do tratamento de popup
# Removeremos o loop complexo e usaremos apenas uma chamada simples

substituicao_antiga = '''        # Aguardar e tratar popup de alerta obrigatório após clicar OK
        if sucesso_ok:
            print("[CARREGANDO] Aguardando popup de alerta após clicar OK...")
            alerta_tratado = False
            
            # Aguardar o alerta aparecer (pode demorar um pouco)
            for tentativa in range(3):
                try:
                    await asyncio.sleep(1)  # Aguarda um pouco antes de verificar
                    print(f"� Tentativa {tentativa + 1} de tratar alerta...")
                    
                    # Verificar se há um dialog/alert ativo
                    page.on("dialog", lambda dialog: dialog.accept())
                    
                    # Aguardar possível alerta JavaScript
                    await asyncio.sleep(2)
                    
                    # Tratar alertas via função específica
                    await tratar_alerta(page)
                    print("[SUCESSO] Popup de alerta tratado com sucesso")
                    alerta_tratado = True
                    break
                    
                except Exception as e:
                    print(f"[AVISO] Tentativa {tentativa + 1} de tratar alerta falhou: {e}")
                    continue
            
            if not alerta_tratado:
                print("[AVISO] Não foi possível tratar o popup de alerta, continuando...")
            
            # Aguardar carregamento da página após o alerta
            print("[CARREGANDO] Aguardando carregamento da página após popup...")'''

substituicao_nova = '''        # Aguardar e tratar popup de alerta obrigatório após clicar OK
        if sucesso_ok:
            print("[CARREGANDO] Aguardando popup de alerta após clicar OK...")
            
            # Usar apenas o sistema centralizado de alertas
            try:
                await tratar_alerta(page)
                print("[SUCESSO] Sistema de popup executado")
            except Exception as e:
                print(f"[AVISO] Erro no sistema de popup: {e}")
            
            # Aguardar carregamento da página após o popup
            print("[CARREGANDO] Aguardando carregamento da página...")'''

print("Arquivo de correção criado.")
print("A substituição deve ser feita manualmente no preenchimento.py")
print("\nProcurar por: '# Aguardar o alerta aparecer (pode demorar um pouco)'")
print("E substituir toda a seção do loop for por uma chamada simples.")
