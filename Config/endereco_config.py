"""
Configuração aprimorada para extração de endereços da ficha técnica.
Versão melhorada da função extrair_endereco_especifico com padrões mais robustos.
"""

import re
from typing import Dict, Optional, Tuple
from bs4 import BeautifulSoup


class EnderecoExtractor:
    """
    Classe responsável por extrair e estruturar dados de endereço de forma robusta.
    """
    
    def __init__(self):
        # Padrões de logradouros comuns
        self.tipos_logradouro = [
            'RUA', 'AVENIDA', 'AV', 'ALAMEDA', 'TRAVESSA', 'PRAÇA', 'PRACA',
            'ESTRADA', 'RODOVIA', 'BECO', 'LARGO', 'QUADRA', 'CONJUNTO',
            'VILA', 'JARDIM', 'PARQUE', 'RESIDENCIAL'
        ]
        
        # Estados brasileiros válidos
        self.estados_validos = [
            'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA',
            'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN',
            'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
        ]
        
        # Palavras que devem ser ignoradas em componentes de endereço
        self.palavras_ignorar = [
            'N/A', 'N/D', 'NULL', 'VAZIO', 'INDEFINIDO', 'SEM', 'DADOS',
            'INFORMACAO', 'INFORMAÇÕES', 'COMPLEMENTO', 'NUMERO', 'BAIRRO',
            'CIDADE', 'ESTADO', 'CEP', 'ENDERECO', 'LOGRADOURO'
        ]

    def extrair_endereco_especifico(self, soup: BeautifulSoup) -> Dict[str, str]:
        """
        Extrai endereço específico e detalhado da aba Cadastro com múltiplas estratégias.
        
        Args:
            soup: Objeto BeautifulSoup com o HTML da página
            
        Returns:
            Dict contendo todos os componentes do endereço estruturados
        """
        try:
            texto_completo = soup.get_text()
            endereco_info = {}
            
            print("🏠 Iniciando extração estruturada de endereço...")
            
            # === ESTRATÉGIA 1: PADRÃO ESTRUTURADO COMPLETO ===
            endereco_estruturado = self._extrair_padrao_estruturado(texto_completo)
            if endereco_estruturado and self._validar_endereco_completo(endereco_estruturado):
                endereco_info = endereco_estruturado
                print("✅ Endereço extraído com padrão estruturado completo")
            else:
                # === ESTRATÉGIA 2: EXTRAÇÃO COMPONENTE POR COMPONENTE ===
                endereco_info = self._extrair_componentes_individuais(texto_completo)
                print("✅ Endereço extraído por componentes individuais")
            
            # === VALIDAÇÃO E LIMPEZA FINAL ===
            endereco_info = self._validar_e_limpar_componentes(endereco_info)
            
            # === MONTAGEM DO ENDEREÇO COMPLETO ===
            endereco_completo = self._montar_endereco_completo(endereco_info)
            
            resultado_final = {
                'endereco_completo': endereco_completo,
                **endereco_info
            }
            
            self._log_endereco_extraido(resultado_final)
            return resultado_final
            
        except Exception as e:
            print(f"❌ Erro na extração de endereço: {e}")
            return self._endereco_padrao_erro()

    def _extrair_padrao_estruturado(self, texto: str) -> Optional[Dict[str, str]]:
        """
        Tenta extrair endereço usando padrões estruturados conhecidos.
        """
        # Padrão 1: Formato completo em uma linha
        # Exemplo: "AVENIDA GOIAS - GOIANIA - N° 1198 - - Bairro CENTRO Cidade - UF GO CEP 74766050"
        padrao_completo = re.compile(
            r'((?:' + '|'.join(self.tipos_logradouro) + r')\s+[A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?)\s*'
            r'-\s*([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?)\s*'
            r'-\s*(?:N°|Nº)\s*(\d+)\s*'
            r'-\s*([^-]*?)\s*'
            r'-\s*Bairro\s+([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s]+?)\s+'
            r'Cidade\s*([^U]*?)\s*'
            r'UF\s+([A-Z]{2})\s*'
            r'CEP\s*(\d{8})',
            re.IGNORECASE | re.MULTILINE
        )
        
        match = padrao_completo.search(texto)
        if match:
            return {
                'endereco': f"{match.group(1).strip()} - {match.group(2).strip()}",
                'numero': match.group(3),
                'complemento': match.group(4).strip() or '-',
                'bairro': match.group(5).strip(),
                'cidade': match.group(6).strip() or '-',
                'uf': match.group(7),
                'cep': match.group(8)
            }
        
        # Padrão 2: Formato simplificado
        # Exemplo: "RUA DAS FLORES 123 CENTRO SAO PAULO SP 01234567"
        padrao_simples = re.compile(
            r'((?:' + '|'.join(self.tipos_logradouro) + r')\s+[A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?)\s+'
            r'(\d{1,6})\s+'
            r'([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s]+?)\s+'
            r'([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s]+?)\s+'
            r'([A-Z]{2})\s+'
            r'(\d{8})',
            re.IGNORECASE
        )
        
        match = padrao_simples.search(texto)
        if match:
            return {
                'endereco': match.group(1).strip(),
                'numero': match.group(2),
                'complemento': '-',
                'bairro': match.group(3).strip(),
                'cidade': match.group(4).strip(),
                'uf': match.group(5),
                'cep': match.group(6)
            }
        
        return None

    def _extrair_componentes_individuais(self, texto: str) -> Dict[str, str]:
        """
        Extrai cada componente do endereço individualmente usando múltiplos padrões.
        """
        componentes = {}
        
        # === LOGRADOURO (ENDEREÇO) ===
        padroes_endereco = [
            # Padrão com label "Endereço:"
            rf'Endereço[:\s]*({"|".join(self.tipos_logradouro)}[\sA-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\-\.]+?)(?:\s*(?:Número|Nº|N°|\d))',
            # Padrão direto do tipo de logradouro
            rf'({"|".join(self.tipos_logradouro)})\s+([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?)(?:\s*(?:\d+|\-\s*Bairro))',
            # Padrão genérico para capturar nomes de ruas
            r'((?:RUA|AVENIDA|AV\.?)\s+[A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]{5,50})'
        ]
        
        for padrao in padroes_endereco:
            match = re.search(padrao, texto, re.IGNORECASE)
            if match:
                grupos = match.groups()
                if len(grupos) == 1:
                    endereco = match.group(1).strip()
                elif len(grupos) >= 2:
                    endereco = f"{match.group(1)} {match.group(2)}".strip()
                else:
                    continue
                
                endereco = self._limpar_endereco(endereco)
                if len(endereco) > 5:
                    componentes['endereco'] = endereco
                    break
        
        # === NÚMERO ===
        padroes_numero = [
            r'(?:Número|Nº|N°)[:\s]*(\d{1,6}|\-)',
            r'([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s]+?)\s+(\d{1,6})\s*(?:\-|Bairro|Complemento)',
            r'(\d{1,6})\s*(?:\-\s*(?:Bairro|Complemento))'
        ]
        
        for padrao in padroes_numero:
            match = re.search(padrao, texto, re.IGNORECASE)
            if match:
                grupos = match.groups()
                # Pega o último grupo que contém números
                numero = None
                for i in range(len(grupos), 0, -1):
                    grupo = match.group(i)
                    if grupo and re.search(r'\d', grupo):
                        numero = grupo.strip()
                        break
                
                if numero and numero != '-' and re.match(r'\d{1,6}', numero):
                    componentes['numero'] = numero
                    break
                if re.match(r'^\d{1,6}$', numero) or numero == '-':
                    componentes['numero'] = numero
                    break
        
        # === COMPLEMENTO ===
        padroes_complemento = [
            r'Complemento[:\s]*([^Bairro\n\r]*?)(?:Bairro|\n|\r|$)',
            r'Compl[:\s]*([^Bairro\n\r]*?)(?:Bairro|\n|\r|$)'
        ]
        
        for padrao in padroes_complemento:
            match = re.search(padrao, texto, re.IGNORECASE)
            if match:
                complemento = match.group(1).strip()
                if complemento and len(complemento) > 0 and complemento != '-':
                    componentes['complemento'] = complemento[:50]  # Limita tamanho
                    break
        
        # === BAIRRO ===
        padroes_bairro = [
            r'Bairro[:\s]*([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?)(?:\s*(?:Cidade|\n|\r|UF))',
            r'\-\s*Bairro\s+([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?)(?:\s*(?:Cidade|\n|\r))'
        ]
        
        for padrao in padroes_bairro:
            match = re.search(padrao, texto, re.IGNORECASE)
            if match:
                bairro = self._limpar_texto(match.group(1))
                if len(bairro) > 2:
                    componentes['bairro'] = bairro[:30]
                    break
        
        # === CIDADE ===
        padroes_cidade = [
            r'Cidade[:\s]*([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]*?)(?:\s*(?:UF|\-\s*UF|\n|\r))',
            r'Bairro\s+[A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]+?\s+Cidade\s+([A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s\-\.]*?)(?:\s*(?:UF|\-))'
        ]
        
        for padrao in padroes_cidade:
            match = re.search(padrao, texto, re.IGNORECASE)
            if match:
                cidade = self._limpar_texto(match.group(1))
                if len(cidade) > 2:
                    componentes['cidade'] = cidade[:30]
                    break
        
        # === UF (ESTADO) ===
        padroes_uf = [
            r'UF[:\s]*([A-Z]{2})(?:\s*(?:CEP|\n|\r))',
            r'\-\s*UF\s+([A-Z]{2})(?:\s*(?:CEP|\n|\r))',
            r'([A-Z]{2})\s+CEP'
        ]
        
        for padrao in padroes_uf:
            match = re.search(padrao, texto, re.IGNORECASE)
            if match:
                uf = match.group(1).upper()
                if uf in self.estados_validos:
                    componentes['uf'] = uf
                    break
        
        # === CEP ===
        padroes_cep = [
            r'CEP[:\s]*(\d{8})(?:\s|$|\n|\r)',
            r'CEP[:\s]*(\d{5}-?\d{3})(?:\s|$|\n|\r)',
            r'UF\s+[A-Z]{2}\s+CEP\s+(\d{8})',
            r'(\d{8})(?:\s*(?:Dados|$|\n|\r))'
        ]
        
        for padrao in padroes_cep:
            match = re.search(padrao, texto, re.IGNORECASE)
            if match:
                cep = re.sub(r'\D', '', match.group(1))  # Remove não-dígitos
                if len(cep) == 8:
                    componentes['cep'] = cep
                    break
        
        # Define valores padrão para componentes não encontrados
        componentes_padrao = ['endereco', 'numero', 'complemento', 'bairro', 'cidade', 'uf', 'cep']
        for comp in componentes_padrao:
            if comp not in componentes:
                componentes[comp] = '-'
        
        return componentes

    def _limpar_endereco(self, endereco: str) -> str:
        """Limpa e padroniza o texto do endereço."""
        if not endereco:
            return '-'
        
        # Remove texto extra depois do endereço
        endereco = re.sub(r'\s*-\s*[A-ZÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞŸ\s]+$', '', endereco)
        endereco = re.sub(r'\s+\d+\s*$', '', endereco)  # Remove números no final
        endereco = re.sub(r'\s+', ' ', endereco).strip()  # Remove espaços extras
        
        return endereco[:80]  # Limita o tamanho

    def _limpar_texto(self, texto: str) -> str:
        """Limpa texto geral removendo caracteres indesejados."""
        if not texto:
            return '-'
        
        texto = texto.strip()
        texto = re.sub(r'\s+', ' ', texto)  # Remove espaços múltiplos
        
        # Remove palavras que devem ser ignoradas
        for palavra in self.palavras_ignorar:
            if texto.upper() == palavra:
                return '-'
        
        return texto

    def _validar_e_limpar_componentes(self, endereco_info: Dict[str, str]) -> Dict[str, str]:
        """Valida e limpa todos os componentes do endereço."""
        componentes_limpos = {}
        
        for campo, valor in endereco_info.items():
            valor_limpo = self._limpar_texto(valor) if valor else '-'
            
            # Validações específicas por campo
            if campo == 'numero':
                if not re.match(r'^(\d{1,6}|\-)$', valor_limpo):
                    valor_limpo = '-'
            elif campo == 'uf':
                if valor_limpo.upper() not in self.estados_validos and valor_limpo != '-':
                    valor_limpo = '-'
            elif campo == 'cep':
                cep_numerico = re.sub(r'\D', '', valor_limpo)
                if len(cep_numerico) == 8:
                    valor_limpo = cep_numerico
                else:
                    valor_limpo = '-'
            
            componentes_limpos[campo] = valor_limpo
        
        return componentes_limpos

    def _montar_endereco_completo(self, endereco_info: Dict[str, str]) -> str:
        """Monta o endereço completo a partir dos componentes."""
        componentes_validos = []
        
        # Endereço base
        if endereco_info.get('endereco', '-') != '-':
            componentes_validos.append(endereco_info['endereco'])
        
        # Número
        if endereco_info.get('numero', '-') != '-':
            componentes_validos.append(f"N° {endereco_info['numero']}")
        
        # Complemento
        if endereco_info.get('complemento', '-') != '-':
            componentes_validos.append(endereco_info['complemento'])
        
        # Bairro
        if endereco_info.get('bairro', '-') != '-':
            componentes_validos.append(endereco_info['bairro'])
        
        # Cidade
        if endereco_info.get('cidade', '-') != '-':
            componentes_validos.append(endereco_info['cidade'])
        
        # UF
        if endereco_info.get('uf', '-') != '-':
            componentes_validos.append(endereco_info['uf'])
        
        # CEP
        if endereco_info.get('cep', '-') != '-':
            componentes_validos.append(f"CEP {endereco_info['cep']}")
        
        return ' - '.join(componentes_validos) if componentes_validos else '-'

    def _validar_endereco_completo(self, endereco_info: Dict[str, str]) -> bool:
        """Valida se o endereço extraído está completo e válido."""
        # Verifica se pelo menos endereço e UF foram encontrados
        endereco_valido = endereco_info.get('endereco', '-') != '-'
        uf_valido = endereco_info.get('uf', '-') in self.estados_validos
        
        return endereco_valido and uf_valido

    def _endereco_padrao_erro(self) -> Dict[str, str]:
        """Retorna estrutura padrão em caso de erro."""
        return {
            'endereco_completo': '-',
            'endereco': '-',
            'numero': '-',
            'complemento': '-',
            'bairro': '-',
            'cidade': '-',
            'uf': '-',
            'cep': '-'
        }

    def _log_endereco_extraido(self, endereco_info: Dict[str, str]) -> None:
        """Log estruturado do endereço extraído."""
        print("🏠 === ENDEREÇO EXTRAÍDO ===")
        for campo, valor in endereco_info.items():
            if campo != 'endereco_completo':
                print(f"🔍 {campo.upper()}: '{valor}'")
        print(f"🏠 COMPLETO: {endereco_info['endereco_completo']}")
        print("🏠 ========================")


# Função para manter compatibilidade com o código existente
def extrair_endereco_especifico(soup: BeautifulSoup) -> Dict[str, str]:
    """
    Função wrapper para manter compatibilidade com o código existente.
    """
    extractor = EnderecoExtractor()
    return extractor.extrair_endereco_especifico(soup)