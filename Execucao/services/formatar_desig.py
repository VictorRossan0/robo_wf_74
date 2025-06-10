# Função para formatar a designação
import re

def formatar_designacao(string):
    """
    Formata a designação conforme o padrão AAA/AA/99999.

    Parâmetros:
    - string (str): String a ser formatada.

    Retorno:
    - str: String formatada ou original se não corresponder ao padrão.
    """
    regex = r"(A{3})(A{2})(\d{5})"
    substituicao = r"\1/\2/\3"
    string_formatada = re.sub(regex, substituicao, string)
    return string_formatada if string_formatada != string else string