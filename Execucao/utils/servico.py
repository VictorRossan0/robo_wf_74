import logging
import asyncio

async def selecionar_servico(page, xpath, servico):
    """
    Seleciona um serviço em um campo de formulário via Playwright.

    Parâmetros:
    - page: Página do Playwright.
    - xpath (str): XPath do campo de serviço.
    - servico (str): Serviço a ser selecionado.

    Retorno:
    - True se o serviço foi selecionado com sucesso, False caso contrário.
    """
    servicos_disponiveis = {
        "300": "300",
        "800": "800",
        "Backbone": "Backbone",
        "BACKUP 3G": "BACKUP 3G",
        "BLD": "BLD",
        "Business Link Flex": "Business Link Flex",
        "Canal de Voz": "Canal de Voz",
        "Customizado": "Customizado",
        "Datasat Plus": "Datasat Plus",
        "Digidial": "Digidial",
        "Fastnet": "Fastnet",
        "INFOSAT Prime - Banda C": "INFOSAT Prime - Banda C",
        "INFOSAT Prime - Banda KA": "INFOSAT Prime - Banda KA",
        "INFOSAT Prime - Banda KU": "INFOSAT Prime - Banda KU",
        "Intranet": "Intranet",
        "IPSAT - Banda KA": "IPSAT - Banda KA",
        "IPSAT - Banda KU": "IPSAT - Banda KU",
        "MPLS": "MPLS",
        "PME ADE": "PME ADE",
        "Primelink": "Primelink",
        "Realidade IP": "Realidade IP",
        "Rede VIP": "Rede VIP",
        "Renpac": "Renpac",
        "Transmux": "Transmux",
        "VIP Único": "VIP Único",
        "VIPLINE": "VIPLINE",
        "VIPLINE+VIPNET": "VIPLINE+VIPNET",
        "VIPPHONE": "VIPPHONE",
        "VPE - PABX Virtual - Voz": "VPE - PABX Virtual - Voz"
    }

    if servico not in servicos_disponiveis:
        logging.error(f"Serviço '{servico}' não é válido.")
        return False

    descricao_servico = servicos_disponiveis[servico]

    try:
        campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=30000)
        await campo_input.click()
        await campo_input.fill("")  # Limpa o campo
        logging.info(f"Preenchendo o campo com o valor: {descricao_servico}")
        await campo_input.fill(descricao_servico)
        await campo_input.press("Enter")
        await asyncio.sleep(1)  # Aguarda a seleção ser processada
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception:
        logging.exception(f"Erro ao preencher o campo para serviço '{servico}'")
        return False
