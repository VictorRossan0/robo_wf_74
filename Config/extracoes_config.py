"""
Configurações aprimoradas para todas as funções de extração específicas.
Complementa endereco_config.py com melhorias para CNL, Contatos, OE/PT e SOL-ID.
"""

import re
from typing import Dict, Optional, List, Tuple
from bs4 import BeautifulSoup


class CNLExtractor:
    """
    Extrator especializado para códigos CNL (Centro de Negócio Local).
    """
    
    def __init__(self):
        # CNLs válidos conhecidos
        self.cnls_validos = [
            'RJO', 'SPO', 'BUT', 'BHZ', 'CWB', 'POA', 'FOR', 'REC', 'SSA', 
            'BSB', 'ARN', 'JPA', 'NAT', 'MAC', 'SLZ', 'THE', 'AJU', 'VIT',
            'CGR', 'CBA', 'GYN', 'FLN', 'BEL', 'MAN', 'RBR', 'PVH', 'BOV'
        ]
        
        # Códigos que devem ser evitados (não são CNL)
        self.codigos_ignorar = [
            'BUT', 'N/A', 'N/D', 'SIM', 'NAO', 'DEF', 'END', 'CEP', 'CPF', 
            'RG', 'UF', 'DOC', 'REG', 'COD', 'NUM', 'TEL', 'FAX', 'WEB'
        ]

    def extrair_cnl_especifico(self, soup: BeautifulSoup) -> str:
        """
        Extrai CNL específico da aba Cadastro com múltiplas estratégias.
        """
        try:
            texto_completo = soup.get_text()
            print("🔍 Iniciando extração de CNL...")
            
            # === ESTRATÉGIA 1: PADRÕES ESPECÍFICOS DE CNL ===
            padroes_cnl_especificos = [
                r'CNL[:\s]*([A-Z]{3})\b',
                r'Centro\s+de\s+Negócios?[:\s]*([A-Z]{3})\b',
                r'Centro\s+de\s+Negocios?[:\s]*([A-Z]{3})\b',
                r'Unidade[:\s]*([A-Z]{3})\b',
                r'Agência[:\s]*([A-Z]{3})\b',
                r'Regional[:\s]*([A-Z]{3})\b',
                r'Filial[:\s]*([A-Z]{3})\b'
            ]
            
            for padrao in padroes_cnl_especificos:
                match = re.search(padrao, texto_completo, re.IGNORECASE)
                if match:
                    cnl_found = match.group(1).upper()
                    if self._validar_cnl(cnl_found):
                        print(f"✅ CNL encontrado (específico): {cnl_found}")
                        return cnl_found
            
            # === ESTRATÉGIA 2: BUSCA POR CONTEXTO ===
            cnl_por_contexto = self._buscar_cnl_por_contexto(texto_completo)
            if cnl_por_contexto:
                print(f"✅ CNL encontrado (contexto): {cnl_por_contexto}")
                return cnl_por_contexto
            
            # === ESTRATÉGIA 3: BUSCA GERAL ===
            all_codes = re.findall(r'\b[A-Z]{3}\b', texto_completo)
            for code in all_codes:
                if self._validar_cnl(code):
                    print(f"✅ CNL encontrado (geral): {code}")
                    return code
            
            print("⚠️ CNL não encontrado")
            return "-"
            
        except Exception as e:
            print(f"❌ Erro ao extrair CNL: {e}")
            return "ERRO_CNL"
    
    def _buscar_cnl_por_contexto(self, texto: str) -> Optional[str]:
        """Busca CNL baseado no contexto da cidade/estado."""
        contextos_cnl = {
            'JOAO PESSOA': 'JPA',
            'JOÃO PESSOA': 'JPA', 
            'PARAIBA': 'JPA',
            'PARAÍBA': 'JPA',
            'RIO DE JANEIRO': 'RJO',
            'SAO PAULO': 'SPO',
            'SÃO PAULO': 'SPO',
            'BELO HORIZONTE': 'BHZ',
            'CURITIBA': 'CWB',
            'PORTO ALEGRE': 'POA',
            'FORTALEZA': 'FOR',
            'RECIFE': 'REC',
            'SALVADOR': 'SSA',
            'BRASILIA': 'BSB',
            'BRASÍLIA': 'BSB'
        }
        
        for cidade, cnl in contextos_cnl.items():
            if cidade in texto.upper():
                return cnl
        
        return None
    
    def _validar_cnl(self, cnl: str) -> bool:
        """Valida se o código é um CNL válido."""
        cnl_upper = cnl.upper()
        return (cnl_upper in self.cnls_validos and 
                cnl_upper not in self.codigos_ignorar)


class ContatoExtractor:
    """
    Extrator especializado para informações de contato (telefone/celular).
    """
    
    def __init__(self):
        # DDDs válidos no Brasil
        self.ddds_validos = [
            '11', '12', '13', '14', '15', '16', '17', '18', '19',  # SP
            '21', '22', '24',  # RJ
            '27', '28',  # ES
            '31', '32', '33', '34', '35', '37', '38',  # MG
            '41', '42', '43', '44', '45', '46',  # PR
            '47', '48', '49',  # SC
            '51', '53', '54', '55',  # RS
            '61',  # DF
            '62', '64',  # GO
            '63',  # TO
            '65', '66',  # MT
            '67',  # MS
            '68',  # AC
            '69',  # RO
            '71', '73', '74', '75', '77',  # BA
            '79',  # SE
            '81', '87',  # PE
            '82',  # AL
            '83',  # PB
            '84',  # RN
            '85', '88',  # CE
            '86', '89',  # PI
            '91', '93', '94',  # PA
            '92', '97',  # AM
            '95',  # RR
            '96',  # AP
            '98', '99'   # MA
        ]

    def extrair_contato_especifico(self, soup: BeautifulSoup) -> Dict[str, str]:
        """
        Extrai contato específico da aba Contatos com priorização.
        Prioriza Telefone, usa Celular como fallback.
        """
        try:
            texto_completo = soup.get_text()
            print("📞 Iniciando extração de contato...")
            
            resultado = {
                'contato': '-',
                'telefone': '-',
                'celular': '-',
                'tipo_encontrado': 'Nenhum'
            }
            
            # === ESTRATÉGIA 1: BUSCA ESPECÍFICA POR LABELS ===
            telefone = self._buscar_por_label(texto_completo, 'telefone')
            celular = self._buscar_por_label(texto_completo, 'celular')
            
            # === ESTRATÉGIA 2: BUSCA POR PADRÕES GENÉRICOS ===
            if not telefone:
                telefone = self._buscar_telefone_generico(texto_completo)
            if not celular:
                celular = self._buscar_celular_generico(texto_completo)
            
            # === ESTRATÉGIA 3: BUSCA QUALQUER NÚMERO ===
            if not telefone and not celular:
                numero_qualquer = self._buscar_numero_qualquer(texto_completo)
                if numero_qualquer:
                    # Determina se é celular (começa com 9) ou telefone
                    if self._e_celular(numero_qualquer):
                        celular = numero_qualquer
                    else:
                        telefone = numero_qualquer
            
            # === LÓGICA DE PRIORIZAÇÃO ===
            resultado['telefone'] = telefone if telefone else '-'
            resultado['celular'] = celular if celular else '-'
            
            if telefone and telefone != '-':
                resultado['contato'] = telefone
                resultado['tipo_encontrado'] = 'Telefone (prioridade)'
            elif celular and celular != '-':
                resultado['contato'] = celular
                resultado['tipo_encontrado'] = 'Celular (fallback)'
            else:
                resultado['contato'] = '-'
                resultado['tipo_encontrado'] = 'Não encontrado'
            
            print(f"📞 Contato extraído: {resultado['contato']} ({resultado['tipo_encontrado']})")
            return resultado
            
        except Exception as e:
            print(f"❌ Erro ao extrair contato: {e}")
            return {'contato': 'ERRO_CONTATO', 'telefone': '-', 'celular': '-', 'tipo_encontrado': 'Erro'}
    
    def _buscar_por_label(self, texto: str, tipo: str) -> Optional[str]:
        """Busca número por label específico."""
        if tipo == 'telefone':
            padroes = [
                r'Telefone[:\s]*(\(?\d{2}\)?\s*\d{4,5}[\-\s]?\d{4})',
                r'Tel[:\s]*(\(?\d{2}\)?\s*\d{4,5}[\-\s]?\d{4})',
                r'Fone[:\s]*(\(?\d{2}\)?\s*\d{4,5}[\-\s]?\d{4})'
            ]
        else:  # celular
            padroes = [
                r'Celular[:\s]*(\(?\d{2}\)?\s*9?\d{4,5}[\-\s]?\d{4})',
                r'Cel[:\s]*(\(?\d{2}\)?\s*9?\d{4,5}[\-\s]?\d{4})',
                r'Mobile[:\s]*(\(?\d{2}\)?\s*9?\d{4,5}[\-\s]?\d{4})'
            ]
        
        for padrao in padroes:
            match = re.search(padrao, texto, re.IGNORECASE)
            if match:
                numero = self._formatar_numero(match.group(1))
                if self._validar_numero(numero):
                    return numero
        
        return None
    
    def _buscar_telefone_generico(self, texto: str) -> Optional[str]:
        """Busca padrões de telefone genéricos."""
        padroes = [
            r'\((\d{2})\)\s*(\d{4})[\-\s]?(\d{4})',  # (11) 1234-5678
            r'(\d{2})\s*(\d{4})[\-\s]?(\d{4})',      # 11 1234-5678
            r'(\d{10})'                               # 1112345678
        ]
        
        for padrao in padroes:
            matches = re.finditer(padrao, texto)
            for match in matches:
                if len(match.groups()) == 3:
                    ddd, parte1, parte2 = match.groups()
                    if ddd in self.ddds_validos and not parte1.startswith('9'):
                        return f"({ddd}) {parte1}-{parte2}"
                else:
                    numero = match.group(1)
                    if len(numero) == 10 and numero[:2] in self.ddds_validos:
                        return f"({numero[:2]}) {numero[2:6]}-{numero[6:]}"
        
        return None
    
    def _buscar_celular_generico(self, texto: str) -> Optional[str]:
        """Busca padrões de celular genéricos."""
        padroes = [
            r'\((\d{2})\)\s*9(\d{4})[\-\s]?(\d{4})',  # (11) 91234-5678
            r'(\d{2})\s*9(\d{4})[\-\s]?(\d{4})',      # 11 91234-5678
            r'(\d{11})'                               # 11912345678
        ]
        
        for padrao in padroes:
            matches = re.finditer(padrao, texto)
            for match in matches:
                if len(match.groups()) == 3:
                    ddd, parte1, parte2 = match.groups()
                    if ddd in self.ddds_validos:
                        return f"({ddd}) 9{parte1}-{parte2}"
                else:
                    numero = match.group(1)
                    if len(numero) == 11 and numero[:2] in self.ddds_validos and numero[2] == '9':
                        return f"({numero[:2]}) {numero[2:7]}-{numero[7:]}"
        
        return None
    
    def _buscar_numero_qualquer(self, texto: str) -> Optional[str]:
        """Busca qualquer padrão de número telefônico."""
        padroes = [
            r'\((\d{2})\)\s*(\d{8,9})',
            r'(\d{2})\s*(\d{8,9})',
            r'(\d{10,11})'
        ]
        
        for padrao in padroes:
            matches = re.finditer(padrao, texto)
            for match in matches:
                if len(match.groups()) == 2:
                    ddd, numero = match.groups()
                    if ddd in self.ddds_validos:
                        return self._formatar_numero_generico(ddd, numero)
                else:
                    numero = match.group(1)
                    if numero[:2] in self.ddds_validos:
                        return self._formatar_numero_completo(numero)
        
        return None
    
    def _formatar_numero(self, numero: str) -> str:
        """Formatar número para padrão consistente."""
        # Remove caracteres não numéricos
        apenas_numeros = re.sub(r'\D', '', numero)
        
        if len(apenas_numeros) == 10:  # telefone
            return f"({apenas_numeros[:2]}) {apenas_numeros[2:6]}-{apenas_numeros[6:]}"
        elif len(apenas_numeros) == 11:  # celular
            return f"({apenas_numeros[:2]}) {apenas_numeros[2:7]}-{apenas_numeros[7:]}"
        
        return numero
    
    def _formatar_numero_generico(self, ddd: str, numero: str) -> str:
        """Formata número genérico com DDD."""
        if len(numero) == 8:
            return f"({ddd}) {numero[:4]}-{numero[4:]}"
        elif len(numero) == 9:
            return f"({ddd}) {numero[:5]}-{numero[5:]}"
        return f"({ddd}) {numero}"
    
    def _formatar_numero_completo(self, numero: str) -> str:
        """Formata número completo."""
        if len(numero) == 10:
            return f"({numero[:2]}) {numero[2:6]}-{numero[6:]}"
        elif len(numero) == 11:
            return f"({numero[:2]}) {numero[2:7]}-{numero[7:]}"
        return numero
    
    def _validar_numero(self, numero: str) -> bool:
        """Valida se o número está em formato válido."""
        apenas_numeros = re.sub(r'\D', '', numero)
        return (len(apenas_numeros) >= 10 and 
                len(apenas_numeros) <= 11 and
                apenas_numeros[:2] in self.ddds_validos)
    
    def _e_celular(self, numero: str) -> bool:
        """Verifica se o número é celular (9º dígito = 9)."""
        apenas_numeros = re.sub(r'\D', '', numero)
        return len(apenas_numeros) == 11 and apenas_numeros[2] == '9'


class OEPTExtractor:
    """
    Extrator especializado para códigos OE/PT (Ordem de Engenharia/Projeto Técnico).
    """
    
    def extrair_oe_pt_especifico(self, soup: BeautifulSoup) -> str:
        """
        Extrai OE/PT específico da aba Adoção com validação rigorosa.
        """
        try:
            texto_completo = soup.get_text()
            print("🏢 Iniciando extração de OE/PT...")
            
            # === ESTRATÉGIA 1: PADRÕES ESPECÍFICOS ===
            padroes_oe_especificos = [
                r'<strong>OE</strong></div><div>\s*(\d{9})',  # HTML específico
                r'OE[:\s]*(\d{9})\b',                        # OE: 744032025
                r'PT[:\s]*(\d{9})\b',                        # PT: 744032025
                r'OE[\/\s]*PT[:\s]*(\d{9})\b',               # OE/PT: 744032025
                r'Órgão\s*Emissor[:\s]*(\d{9})\b',           # Órgão Emissor
                r'Ordem\s*de\s*Engenharia[:\s]*(\d{9})\b',   # Ordem de Engenharia
                r'Projeto\s*Técnico[:\s]*(\d{9})\b'          # Projeto Técnico
            ]
            
            for padrao in padroes_oe_especificos:
                match = re.search(padrao, texto_completo, re.IGNORECASE)
                if match:
                    oe_pt = match.group(1)
                    if self._validar_oe_pt(oe_pt):
                        print(f"✅ OE/PT encontrado (específico): {oe_pt}")
                        return oe_pt
            
            # === ESTRATÉGIA 2: PADRÕES FORMATADOS ===
            padroes_formatados = [
                r'(?:OE|PT)\s*[\-\:]\s*(\d{5}/\d{4})\b',  # OE - 12345/2025
                r'(\d{5}/\d{4})\b',                       # 12345/2025 direto
                r'(?:OE|PT)\s*[\-\:]\s*(\d{4}\.\d{3}\.\d{2})\b'  # Formato pontilhado
            ]
            
            for padrao in padroes_formatados:
                match = re.search(padrao, texto_completo, re.IGNORECASE)
                if match:
                    oe_pt = match.group(1)
                    print(f"✅ OE/PT encontrado (formatado): {oe_pt}")
                    return oe_pt
            
            # === ESTRATÉGIA 3: BUSCA CONTEXTUAL ===
            oe_pt_contextual = self._buscar_oe_pt_contextual(texto_completo)
            if oe_pt_contextual:
                print(f"✅ OE/PT encontrado (contextual): {oe_pt_contextual}")
                return oe_pt_contextual
            
            print("⚠️ OE/PT não encontrado")
            return "-"
            
        except Exception as e:
            print(f"❌ Erro ao extrair OE/PT: {e}")
            return "ERRO_OE"
    
    def _buscar_oe_pt_contextual(self, texto: str) -> Optional[str]:
        """Busca OE/PT baseado no contexto da página."""
        # Procura em seções específicas
        secoes_relevantes = [
            'adoção', 'ativação', 'construir', 'aprovisionar', 
            'projeto', 'engenharia', 'técnico', 'obra'
        ]
        
        for secao in secoes_relevantes:
            # Busca números de 9 dígitos próximos a essas palavras
            padrao_contextual = rf'{secao}.*?(\d{{9}})'
            match = re.search(padrao_contextual, texto, re.IGNORECASE | re.DOTALL)
            if match:
                numero = match.group(1)
                if self._validar_oe_pt(numero):
                    return numero
        
        return None
    
    def _validar_oe_pt(self, oe_pt: str) -> bool:
        """Valida se o código OE/PT está em formato válido."""
        # Formato padrão: 9 dígitos
        if re.match(r'^\d{9}$', oe_pt):
            # Evita números muito pequenos ou muito uniformes
            if not (oe_pt.startswith('000') or oe_pt == '999999999' or len(set(oe_pt)) < 3):
                return True
        
        # Formato alternativo: XXXXX/YYYY
        if re.match(r'^\d{5}/\d{4}$', oe_pt):
            return True
        
        return False


class SOLIDExtractor:
    """
    Extrator especializado para códigos SOL-ID CLA.
    """
    
    def extrair_sol_id_especifico(self, soup: BeautifulSoup) -> str:
        """
        Extrai SOL-ID específico da aba Definir Solução de Acesso.
        Evita confusão com números de CIR.
        """
        try:
            texto_completo = soup.get_text()
            print("⚙️ Iniciando extração de SOL-ID...")
            
            # === ESTRATÉGIA 1: PADRÕES MAIS ESPECÍFICOS ===
            padroes_sol_especificos = [
                r'SOL[-\s]*ID\s*CLA[:\s]*(\d{7})\b',      # SOL-ID CLA: 2630716
                r'SOL[-\s]*ID[:\s]*(\d{7})\b',            # SOL-ID: 2630716
                r'Solicitação\s*CLA[:\s]*(\d{7})\b',      # Solicitação CLA
                r'ID\s*CLA[:\s]*(\d{7})\b',               # ID CLA: 2630716
                r'Código\s*Solução[:\s]*(\d{7})\b',       # Código Solução
                r'CLA[:\s]*(\d{7})\b'                     # CLA: 2630716
            ]
            
            for padrao in padroes_sol_especificos:
                match = re.search(padrao, texto_completo, re.IGNORECASE)
                if match:
                    sol_id = match.group(1)
                    if self._validar_sol_id(sol_id, texto_completo):
                        print(f"✅ SOL-ID encontrado (específico): {sol_id}")
                        return sol_id
            
            # === ESTRATÉGIA 2: BUSCA CONTEXTUAL ===
            sol_id_contextual = self._buscar_sol_id_contextual(texto_completo)
            if sol_id_contextual:
                print(f"✅ SOL-ID encontrado (contextual): {sol_id_contextual}")
                return sol_id_contextual
            
            # === ESTRATÉGIA 3: NÚMEROS DE 7 DÍGITOS (COM VALIDAÇÃO) ===
            numeros_7_digitos = re.findall(r'\b(\d{7})\b', texto_completo)
            for numero in numeros_7_digitos:
                if self._validar_sol_id(numero, texto_completo):
                    print(f"✅ SOL-ID encontrado (7 dígitos): {numero}")
                    return numero
            
            print("⚠️ SOL-ID não encontrado")
            return "-"
            
        except Exception as e:
            print(f"❌ Erro ao extrair SOL-ID: {e}")
            return "ERRO_SOLID"
    
    def _buscar_sol_id_contextual(self, texto: str) -> Optional[str]:
        """Busca SOL-ID baseado no contexto da aba."""
        contextos_relevantes = [
            'solução', 'acesso', 'definir', 'cla', 'solid',
            'provisionamento', 'configuração', 'ativação'
        ]
        
        for contexto in contextos_relevantes:
            # Busca números de 7 dígitos próximos a essas palavras
            padrao_contextual = rf'{contexto}.*?(\d{{7}})'
            match = re.search(padrao_contextual, texto, re.IGNORECASE | re.DOTALL)
            if match:
                numero = match.group(1)
                if self._validar_sol_id(numero, texto):
                    return numero
        
        return None
    
    def _validar_sol_id(self, sol_id: str, texto_completo: str) -> bool:
        """
        Valida se é um SOL-ID válido e não um número de CIR.
        """
        # Deve ter exatamente 7 dígitos
        if not re.match(r'^\d{7}$', sol_id):
            return False
        
        # Não deve fazer parte de um número de CIR (formato XXXXXXX/A)
        if re.search(rf'{sol_id}/[A-Z]', texto_completo):
            return False
        
        # Não deve ser muito uniforme ou inválido
        if sol_id == '0000000' or sol_id == '9999999' or len(set(sol_id)) < 3:
            return False
        
        # Não deve começar com 00 (improvável para SOL-ID)
        if sol_id.startswith('00'):
            return False
        
        return True


# === FUNÇÕES DE COMPATIBILIDADE ===

def extrair_cnl_especifico(soup: BeautifulSoup) -> str:
    """Função wrapper para compatibilidade."""
    extractor = CNLExtractor()
    return extractor.extrair_cnl_especifico(soup)


def extrair_contato_especifico(soup: BeautifulSoup) -> Dict[str, str]:
    """Função wrapper para compatibilidade."""
    extractor = ContatoExtractor()
    return extractor.extrair_contato_especifico(soup)


def extrair_oe_pt_especifico(soup: BeautifulSoup) -> str:
    """Função wrapper para compatibilidade."""
    extractor = OEPTExtractor()
    return extractor.extrair_oe_pt_especifico(soup)


def extrair_sol_id_especifico(soup: BeautifulSoup) -> str:
    """Função wrapper para compatibilidade."""
    extractor = SOLIDExtractor()
    return extractor.extrair_sol_id_especifico(soup)