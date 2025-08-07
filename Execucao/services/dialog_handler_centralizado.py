"""
DIALOG HANDLER CENTRALIZADO - CORREÇÃO CRÍTICA
Substitui todos os handlers conflitantes por um sistema único e robusto
"""
import asyncio
import logging
from typing import Optional, Dict, Any
from datetime import datetime

class DialogHandlerCentralizado:
    """Handler centralizado para todos os diálogos/alerts do sistema"""
    
    def __init__(self):
        self.dialog_ativo = False
        self.dialog_lock = asyncio.Lock()
        self.ultimo_dialog = None
        self.handlers_configurados = set()
    
    async def configurar_handler_unico(self, page):
        """Configura UM ÚNICO handler global para a página"""
        if page in self.handlers_configurados:
            logging.warning("Handler já configurado para esta página, ignorando...")
            return
        
        # Remove handlers anteriores se existirem
        try:
            await page.remove_listener('dialog', self._handle_dialog)
        except:
            pass
        
        # Configura o handler único
        await page.add_listener('dialog', self._handle_dialog)
        self.handlers_configurados.add(page)
        logging.info("✅ Handler único configurado com sucesso")
    
    async def _handle_dialog(self, dialog):
        """Handler único para todos os diálogos"""
        async with self.dialog_lock:
            if self.dialog_ativo:
                logging.warning(f"⚠️ Diálogo já está sendo processado, ignorando: {dialog.message}")
                return
            
            self.dialog_ativo = True
            self.ultimo_dialog = {
                'message': dialog.message,
                'type': dialog.type,
                'timestamp': datetime.now()
            }
            
            try:
                logging.info(f"📱 Dialog detectado: {dialog.type} - {dialog.message}")
                
                # Aceita o diálogo automaticamente
                await dialog.accept()
                logging.info("✅ Dialog aceito com sucesso")
                
            except Exception as e:
                logging.error(f"❌ Erro ao aceitar dialog: {e}")
                try:
                    await dialog.dismiss()
                    logging.info("⚠️ Dialog dispensado como fallback")
                except:
                    logging.error("❌ Falha total no tratamento do dialog")
            
            finally:
                self.dialog_ativo = False
                await asyncio.sleep(0.5)  # Pausa para estabilização
    
    async def aguardar_sem_dialogs(self, timeout_segundos=5):
        """Aguarda até não haver diálogos ativos"""
        inicio = asyncio.get_event_loop().time()
        while self.dialog_ativo:
            if asyncio.get_event_loop().time() - inicio > timeout_segundos:
                logging.warning("⏰ Timeout aguardando dialog finalizar")
                break
            await asyncio.sleep(0.1)
    
    async def limpar_handlers(self, page):
        """Remove handlers da página"""
        try:
            await page.remove_listener('dialog', self._handle_dialog)
            self.handlers_configurados.discard(page)
            logging.info("🧹 Handlers removidos da página")
        except Exception as e:
            logging.warning(f"Erro ao remover handlers: {e}")

# Instância singleton global
dialog_handler_global = DialogHandlerCentralizado()

# Funções de conveniência para compatibilidade
async def configurar_dialog_handler(page):
    """Configura o handler único na página"""
    return await dialog_handler_global.configurar_handler_unico(page)

async def aguardar_dialogs_finalizados(page, timeout=5):
    """Aguarda diálogos serem finalizados"""
    return await dialog_handler_global.aguardar_sem_dialogs(timeout)

async def limpar_dialog_handlers(page):
    """Remove handlers da página"""
    return await dialog_handler_global.limpar_handlers(page)
