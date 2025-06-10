import pyautogui

def descer_tela_com_scroll_pyautogui(num_scroll=10):
    """
    Desce a tela utilizando o scroll do mouse via pyautogui.

    Parâmetros:
    - num_scroll (int): Quantidade de "rolagens" para descer a tela. Padrão é 10.

    Retorno:
    - None
    """
    pyautogui.scroll(-10 * num_scroll)