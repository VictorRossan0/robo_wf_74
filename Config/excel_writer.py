"""
Módulo opcional para salvar observações de volta no Excel
"""

import pandas as pd
import logging
from datetime import datetime

def salvar_observacao_no_excel(arquivo_excel, id_linha, nova_obs):
    """
    Salva a observação de volta no arquivo Excel (OPCIONAL)
    
    Parâmetros:
    - arquivo_excel: Nome do arquivo Excel
    - id_linha: ID da linha a ser atualizada
    - nova_obs: Nova observação a ser salva
    """
    try:
        # Lê o arquivo Excel
        df = pd.read_excel(arquivo_excel)
        
        # Encontra a linha pelo ID
        mask = df['id'] == id_linha
        
        if mask.any():
            # Atualiza a observação
            df.loc[mask, 'obs'] = nova_obs
            
            # Adiciona timestamp da última atualização (opcional)
            df.loc[mask, 'ultima_atualizacao'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Salva de volta no Excel
            df.to_excel(arquivo_excel, index=False)
            
            logging.info(f"[EXCEL] ID {id_linha}: Observação salva no arquivo Excel: '{nova_obs}'")
            return True
        else:
            logging.warning(f"[EXCEL] ID {id_linha}: Não encontrado no arquivo Excel")
            return False
            
    except Exception as e:
        logging.error(f"[EXCEL] Erro ao salvar observação no Excel: {e}")
        return False

# Para ativar esta funcionalidade, substitua atualizar_observacao_excel por salvar_observacao_no_excel
