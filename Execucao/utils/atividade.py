import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def selecionar_atividade(driver, xpath, atividade):
    """
    Seleciona uma atividade em um campo de formulário via Selenium.

    Parâmetros:
    - driver: WebDriver do Selenium.
    - xpath (str): XPath do campo de atividade.
    - atividade (str): Atividade a ser selecionada.

    Retorno:
    - True se a atividade foi selecionada com sucesso, False caso contrário.
    """
    atividades_disponiveis = {
        "Alteração de Acesso": "Alteração de Acesso",
        "Alteração de Central": "Alteração de Central",
        "Alteração de Endereço": "Alteração de Endereço",
        "Alteração de Equipamento": "Alteração de Equipamento",
        "Alteração de Facilidade": "Alteração de Facilidade",
        "Alteração de Serviço": "Alteração de Serviço",
        "Alteração de Velocidade": "Alteração de Velocidade",
        "Alteração de Versão/Software": "Alteração de Versão/Software",
        "Ampliação de Infraestrutura": "Ampliação de Infraestrutura",
        "Ampliação de Infraestrutura Elétrica": "Ampliação de Infraestrutura Elétrica",
        "Ampliação de Infraestrutura Óptica": "Ampliação de Infraestrutura Óptica",
        "Aplicação de QoS": "Aplicação de QoS",
        "Atendimento Equipe Externa": "Atendimento Equipe Externa",
        "Ativação de Backbone": "Ativação de Backbone",
        "Ativação de Dados": "Ativação de Dados",
        "Ativação de Voz": "Ativação de Voz",
        "Ativação de Voz com Portabilidade": "Ativação de Voz com Portabilidade",
        "Bypass": "Bypass",
        "Configuração de Equipamento": "Configuração de Equipamento",
        "Desativação de Circuito": "Desativação de Circuito",
        "Execução de Infraestrutura": "Execução de Infraestrutura",
        "Execução de MUX": "Execução de MUX",
        "Melhoria na Estação": "Melhoria na Estação",
        "Físico e Lógico": "Físico e Lógico",
        "Fusão Cliente": "Fusão Cliente",
        "Instalação de Novo Elemento": "Instalação de Novo Elemento",
        "Instalação de Placa/Módulo": "Instalação de Placa/Módulo",
        "Instalação de SFP": "Instalação de SFP",
        "Lançamento de Cabo": "Lançamento de Cabo",
        "Migração": "Migração",
        "Mudança Interna": "Mudança Interna",
        "Pré-Ativação": "Pré-Ativação",
        "Pré-Ativação de Acesso": "Pré-Ativação de Acesso",
        "Pré-Ativação de Portabilidade": "Pré-Ativação de Portabilidade",
        "Preparação de Centro Local": "Preparação de Centro Local",
        "Preparação de POP": "Preparação de POP",
        "Recuperação de Fibra Óptica": "Recuperação de Fibra Óptica",
        "Retirada de Equipamento": "Retirada de Equipamento",
        "Retirada de Placa/Módulo": "Retirada de Placa/Módulo",
        "Subida de Equipamento": "Subida de Equipamento",
        "Técnico Simultâneo": "Técnico Simultâneo",
        "Testes Fim-a-Fim": "Testes Fim-a-Fim",
        "Vistoria": "Vistoria"
    }

    if atividade not in atividades_disponiveis:
        logging.error(f"Atividade '{atividade}' não é válida.")
        return False

    descricao_atividade = atividades_disponiveis[atividade]

    try:
        campo_input = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, xpath))
        )
        campo_input.clear()
        logging.info(f"Preenchendo o campo com o valor: {descricao_atividade}")
        campo_input.send_keys(descricao_atividade)
        campo_input.send_keys(Keys.ENTER)
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception as e:
        logging.exception(f"Erro ao preencher o campo para atividade '{atividade}': {e}")
        return False
