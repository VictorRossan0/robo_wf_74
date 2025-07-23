import logging
import asyncio

async def selecionar_cm(page, xpath, cm):
    """
    Seleciona um CM em um campo de formulário via Playwright.

    Parâmetros:
    - page: Página do Playwright.
    - xpath (str): XPath do campo de CM.
    - cm (str): Código do CM a ser selecionado.

    Retorno:
    - True se o CM foi selecionado com sucesso, False caso contrário.
    """
    cms_disponiveis = {
        "BNU": "BNU",
        "CCO": "CCO",
        "CSL": "CSL",
        "CTA": "CTA",
        "CUA": "CUA",
        "FNS": "FNS",
        "IAI": "IAI",
        "JCA": "JCA",
        "JVE": "JVE",
        "LGS": "LGS",
        "NHO": "NHO",
        "PAE": "PAE",
        "PAS": "PAS",
        "PLT": "PLT",
        "SAN": "SAN",
        "SCR": "SCR",
        "SMA": "SMA",
        "UGN": "UGN",
        "BRU": "BRU",
        "CAS": "CAS",
        "OCO": "OCO",
        "PPE": "PPE",
        "RPO": "RPO",
        "SJC": "SJC",
        "SOC": "SOC",
        "SPO": "SPO",
        "SRR": "SRR",
        "STS": "STS",
        "SNE": "SNE",
        "BHE": "BHE",
        "GVS": "GVS",
        "JFA": "JFA",
        "MCL": "MCL",
        "ULA": "ULA",
        "VGA": "VGA",
        "CGE": "CGE",
        "CSC": "CSC",
        "FOZ": "FOZ",
        "LDA": "LDA",
        "MGA": "MGA",
        "PGO": "PGO",
        "PNG": "PNG",
        "CPS": "CPS",
        "RJO": "RJO",
        "VRD": "VRD",
        "VTA": "VTA",
        "CIM": "CIM",
        "CNA": "CNA",
        "SMT": "SMT",
        "BSA": "BSA",
        "VCA": "VCA",
        "FSA": "FSA",
        "ILH": "ILH",
        "SDR": "SDR",
        "AJU": "AJU",
        "MCO": "MCO",
        "FLA": "FLA",
        "JNE": "JNE",
        "JPA": "JPA",
        "RCE": "RCE",
        "TSA": "TSA",
        "MRO": "MRO",
        "NTL": "NTL",
        "BAG": "BAG",
        "BES": "BES",
        "BLM": "BLM",
        "BVA": "BVA",
        "CBA": "CBA",
        "CPE": "CPE",
        "CWL": "CWL",
        "GNA": "GNA",
        "ITZ": "ITZ",
        "JIP": "JIP",
        "MNS": "MNS",
        "PMJ": "PMJ",
        "PVO": "PVO",
        "RBO": "RBO",
        "ROI": "ROI",
        "SLS": "SLS",
        "SNO": "SNO",
        "MBA": "MBA",
        "SRM": "SRM",
        "MPA": "MPA",
        "ATM": "ATM",
        "RDO": "RDO",
        "DOS": "DOS",
        "ANS": "ANS",
        "RVD": "RVD"
    }

    if cm not in cms_disponiveis:
        logging.error(f"CM '{cm}' não é válido.")
        return False

    descricao_cm = cms_disponiveis[cm]

    try:
        campo_input = await page.wait_for_selector(f"{xpath}", state='visible', timeout=30000)
        await campo_input.click()
        await campo_input.fill("")  # Limpa o campo
        logging.info(f"Preenchendo o campo com o valor: {descricao_cm}")
        await campo_input.fill(descricao_cm)
        await campo_input.press("Enter")
        await asyncio.sleep(1)  # Aguarda a seleção ser processada
        logging.info("Campo preenchido com sucesso.")
        return True
    except Exception:
        logging.exception(f"Erro ao preencher o campo para CM '{cm}'")
        return False
