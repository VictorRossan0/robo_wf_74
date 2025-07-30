import asyncio
import logging

class PopupHandler:
    """
    Classe para gerenciar popups/alertas de forma centralizada e evitar conflitos.
    """
    def __init__(self):
        self.handler_ativo = False
        self.popup_detectado = False
        self.ultimo_popup = ""
        self.page_atual = None

    async def configurar_handler_global(self, page):
        """
        Configura um handler global para a página atual.
        Remove qualquer handler anterior antes de configurar.
        """
        self.page_atual = page
        self.popup_detectado = False
        self.ultimo_popup = ""
        
        # Remover handlers existentes (se houver)
        try:
            page.remove_all_listeners("dialog")
        except:
            pass
        
        # Configurar novo handler
        def handle_popup(dialog):
            if not self.handler_ativo:
                self.handler_ativo = True
                try:
                    self.popup_detectado = True
                    self.ultimo_popup = dialog.message
                    print(f"[ALERTA] Popup detectado: {self.ultimo_popup}")
                    logging.info(f"Popup detectado: {self.ultimo_popup}")
                    
                    # Aceitar o popup
                    dialog.accept()
                    print("[SUCESSO] Popup aceito automaticamente")
                    logging.info("Popup aceito")
                    
                except Exception as e:
                    print(f"[ERRO] Erro ao tratar popup: {e}")
                    logging.error(f"Erro ao tratar popup: {e}")
                finally:
                    self.handler_ativo = False
        
        page.on("dialog", handle_popup)
        print("[CONFIG] Handler global de popup configurado")

    async def aguardar_e_tratar_popup(self, timeout_segundos=10):
        """
        Aguarda por um popup por um tempo específico e o trata automaticamente.
        
        Retorna:
        - True se um popup foi detectado e tratado
        - False se nenhum popup foi encontrado
        """
        self.popup_detectado = False
        inicio = asyncio.get_event_loop().time()
        
        print(f"[AGUARDO] Aguardando popup por {timeout_segundos} segundos...")
        
        while (asyncio.get_event_loop().time() - inicio) < timeout_segundos:
            if self.popup_detectado:
                print(f"[SUCESSO] Popup tratado: {self.ultimo_popup}")
                await asyncio.sleep(1)  # Aguarda estabilizar
                return True
            await asyncio.sleep(0.5)
        
        print("[INFO] Nenhum popup detectado no tempo limite")
        return False

    def limpar_handlers(self):
        """
        Remove todos os handlers da página atual.
        """
        if self.page_atual:
            try:
                self.page_atual.remove_all_listeners("dialog")
                print("[LIMPEZA] Handlers de popup limpos")
            except:
                pass
        
        self.handler_ativo = False
        self.popup_detectado = False
        self.ultimo_popup = ""

# Instância global para uso em todo o sistema
popup_manager = PopupHandler()
