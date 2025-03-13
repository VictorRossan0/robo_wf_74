# Função para esperar imagens

import time
import pyautogui

def esperar_pela_imagem(caminho_imagem, confidence=0.8, intervalo_espera=1, tentativas_maximas=30):
    
    tentativas = 0
    
    while tentativas < tentativas_maximas:
        try:
            # Tenta localizar a imagem na tela
            executarMux = pyautogui.locateCenterOnScreen(caminho_imagem, confidence=confidence, grayscale=True)
            if executarMux:
                return executarMux
        
        except pyautogui.ImageNotFoundException as e:
            # Se ocorrer uma exceção, você pode lidar com ela ou simplesmente passar
            pass
        
        # Se a imagem não foi encontrada, espere um tempo antes de tentar novamente
        time.sleep(intervalo_espera)
        tentativas += 1
        print(f"Tentativa {tentativas}: Imagem não encontrada, tentando novamente...")
    
    # Se a imagem não for encontrada após o número máximo de tentativas, retorne None
    print("Imagem não encontrada após o limite de tentativas.")
    return None