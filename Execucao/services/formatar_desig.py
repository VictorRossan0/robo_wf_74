# Função para formatar a designação
import re

def formatar_designacao(string):

    regex = r"(A{3})(A{2})(\d{5})"
    substituicao = r"\1/\2/\3"
    string_formatada = re.sub(regex, substituicao, string)
    return string_formatada if string_formatada != string else string