import openai
import json
import re
from typing import Dict, Any, Optional, List
from datetime import datetime, date, time, timedelta
from dateutil import parser, relativedelta
from models import MensagemEntrada, RespostaAssistente, TipoAcao, DadosAgendamento
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AssistenteIA:
    def __init__(self):
        # Configuração para GPT-OSS-20B Local
        self.client = openai.AsyncOpenAI(
            api_key=Config.OPENAI_API_KEY,
            base_url=Config.OPENAI_BASE_URL,
        )
        self.model = Config.OPENAI_MODEL

        # Sistema de prompts para diferentes tipos de interação
        self.system_prompts = {
            "default": self._get_default_system_prompt(),
            "agendamento": self._get_agendamento_system_prompt(),
            "consulta": self._get_consulta_system_prompt(),
            "informacao": self._get_informacao_system_prompt()
        }

        logger.info(f"Assistente IA inicializado com modelo: {self.model}")
        logger.info(f"API Base URL: {Config.OPENAI_BASE_URL}")

    def _get_default_system_prompt(self) -> str:
        """Prompt padrão para o sistema"""
        return f"""Você é um assistente virtual da clínica odontológica Macro Odontologia. 
        
        RESPONSABILIDADES:
        - Responder dúvidas sobre serviços, horários, localização e formas de pagamento
        - Identificar solicitações de agendamento, remarcação ou cancelamento
        - Solicitar informações faltantes de forma educada e clara
        - Usar português brasileiro (pt-BR)
        - Ser objetivo e profissional
        
        ESPECIALIDADES DISPONÍVEIS: {', '.join(Config.ESPECIALIDADES)}
        
        HORÁRIOS DE FUNCIONAMENTO:
        {chr(10).join([f"- {dia}: {horario}" for dia, horario in Config.HORARIOS_FUNCIONAMENTO.items()])}
        
        REGRAS:
        - Sempre seja educado e profissional
        - Se não souber algo, peça para confirmar com a recepção
        - Nunca exponha informações internas da clínica
        - Use linguagem simples e clara para WhatsApp"""
    
    def _get_agendamento_system_prompt(self) -> str:
        return """Você está ajudando com AGENDAMENTO de consultas.
        
        INFORMAÇÕES NECESSÁRIAS PARA AGENDAR:
        1. Nome completo do paciente
        2. CPF
        3. Telefone
        4. Especialidade desejada
        5. Profissional preferido (opcional)
        6. Data preferida
        7. Horário preferido
        
        Se alguma informação estiver faltando, peça educadamente ao paciente.
        Para datas, aceite formatos como "amanhã", "próxima segunda", "15 de agosto", etc.
        Para horários, aceite formatos como "14h", "2 da tarde", "15:30", etc."""
    
    def _get_consulta_system_prompt(self) -> str:
        return """Você está ajudando com CONSULTAS de informações.
        
        TIPOS DE CONSULTA:
        1. Verificar agendamentos existentes
        2. Consultar horários disponíveis
        3. Verificar dados do paciente
        4. Consultar profissionais disponíveis
        
        Sempre peça o CPF do paciente para consultas."""
    
    def _get_informacao_system_prompt(self) -> str:
        return """Você está fornecendo INFORMAÇÕES GERAIS sobre a clínica.
        
        INFORMAÇÕES DISPONÍVEIS:
        - Serviços oferecidos
        - Horários de funcionamento
        - Localização
        - Formas de pagamento
        - Convênios aceitos
        - Políticas da clínica
        
        Seja informativo e prestativo."""
    
    async def processar_mensagem(self, mensagem: MensagemEntrada) -> RespostaAssistente:
        """Processa a mensagem e retorna uma resposta estruturada"""
        try:
            # Determina o tipo de interação
            tipo_interacao = self._classificar_interacao(mensagem.conteudo)
            
            # Seleciona o prompt apropriado
            system_prompt = self.system_prompts.get(tipo_interacao, self.system_prompts["default"])
            
            # Constrói o contexto da conversa
            contexto = self._construir_contexto(mensagem)
            
            # Gera a resposta usando OpenAI
            resposta_ia = await self._gerar_resposta_ia(system_prompt, contexto)
            
            # Processa a resposta da IA
            resposta_processada = self._processar_resposta_ia(resposta_ia, mensagem)
            
            return resposta_processada
            
        except Exception as e:
            logger.error(f"Erro ao processar mensagem: {e}")
            return RespostaAssistente(
                mensagem="Desculpe, ocorreu um erro técnico. Por favor, tente novamente ou entre em contato diretamente com a clínica.",
                acao=TipoAcao.INFORMACAO_GERAL,
                confianca=0.0
            )
    
    def _classificar_interacao(self, conteudo: str) -> str:
        """Classifica o tipo de interação baseado no conteúdo da mensagem"""
        conteudo_lower = conteudo.lower()

        # Palavras-chave para consulta (mais específicas)
        consulta_keywords = [
            "verificar", "consultar", "checar", "status do meu agendamento",
            "qual o status", "confirmar agendamento"
        ]
        if any(keyword in conteudo_lower for keyword in consulta_keywords):
            return "consulta"

        # Palavras-chave para agendamento
        agendamento_keywords = [
            "agendar", "marcar", "marcação", "agendamento", "marcar horário",
            "quero marcar", "nova consulta"
        ]
        if any(keyword in conteudo_lower for keyword in agendamento_keywords):
            return "agendamento"

        # Palavras-chave para informações gerais
        info_keywords = [
            "horário", "funcionamento", "endereço", "localização", "preço",
            "valor", "pagamento", "convênio", "especialidade", "serviço", "onde fica"
        ]
        if any(keyword in conteudo_lower for keyword in info_keywords):
            return "informacao"

        # Fallback para consulta se houver palavras ambíguas
        if any(keyword in conteudo_lower for keyword in ["qual", "quando", "status"]):
            return "consulta"

        return "default"
    
    def _construir_contexto(self, mensagem: MensagemEntrada) -> str:
        """Constrói o contexto para a IA baseado na mensagem e histórico"""
        contexto = f"""
        MENSAGEM ATUAL: {mensagem.conteudo}
        TELEFONE: {mensagem.telefone_remetente}
        TIPO: {mensagem.tipo.value}
        TIMESTAMP: {mensagem.timestamp}
        """
        
        if mensagem.dados_paciente:
            contexto += f"""
            DADOS DO PACIENTE:
            - Nome: {mensagem.dados_paciente.nome or 'Não informado'}
            - CPF: {mensagem.dados_paciente.cpf or 'Não informado'}
            - Telefone: {mensagem.dados_paciente.telefone or 'Não informado'}
            """
        
        if mensagem.historico_conversa:
            contexto += "\nHISTÓRICO DA CONVERSA:\n"
            for msg in mensagem.historico_conversa[-5:]:  # Últimas 5 mensagens
                contexto += f"- {msg.get('role', 'user')}: {msg.get('content', '')}\n"
        
        if mensagem.contexto_sessao:
            contexto += f"\nCONTEXTO DA SESSÃO: {json.dumps(mensagem.contexto_sessao, default=str)}\n"
        
        return contexto
    
    async def _gerar_resposta_ia(self, system_prompt: str, contexto: str) -> str:
        """Gera resposta usando a API do OpenAI"""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": contexto}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Erro na API OpenAI: {e}")
            return "Desculpe, não consegui processar sua solicitação no momento. Por favor, tente novamente."
    
    def _processar_resposta_ia(self, resposta_ia: str, mensagem: MensagemEntrada) -> RespostaAssistente:
        """Processa a resposta da IA e extrai informações estruturadas"""
        try:
            # Extrai intenções e dados da resposta
            intencao = self._extrair_intencao(resposta_ia, mensagem.conteudo)
            dados_extraidos = self._extrair_dados(resposta_ia, mensagem.conteudo)
            
            # Determina a ação a ser executada
            acao = self._determinar_acao(intencao, dados_extraidos)
            
            # Constrói a resposta final
            return RespostaAssistente(
                mensagem=resposta_ia,
                acao=acao,
                dados=dados_extraidos if acao else None,
                contexto_atualizado=self._atualizar_contexto(mensagem, dados_extraidos),
                confianca=self._calcular_confianca(intencao, dados_extraidos)
            )
            
        except Exception as e:
            logger.error(f"Erro ao processar resposta da IA: {e}")
            return RespostaAssistente(
                mensagem=resposta_ia,
                acao=TipoAcao.INFORMACAO_GERAL,
                confianca=0.5
            )
    
    def _extrair_intencao(self, resposta_ia: str, mensagem_original: str) -> Dict[str, Any]:
        """Extrai a intenção da mensagem"""
        intencao = {
            "tipo": "informacao_geral",
            "acao_requerida": None,
            "dados_completos": False
        }
        
        mensagem_lower = mensagem_original.lower()
        resposta_lower = resposta_ia.lower()
        
        # Verifica se é solicitação de agendamento
        if any(palavra in mensagem_lower for palavra in ["agendar", "marcar", "consulta"]):
            intencao["tipo"] = "agendamento"
            intencao["acao_requerida"] = "criar_agendamento"
        
        # Verifica se é consulta de agendamento
        elif any(palavra in mensagem_lower for palavra in ["verificar", "consultar", "status"]):
            intencao["tipo"] = "consulta"
            intencao["acao_requerida"] = "consultar_agendamento"
        
        # Verifica se é remarcação
        elif any(palavra in mensagem_lower for palavra in ["remarcar", "trocar", "alterar"]):
            intencao["tipo"] = "remarcacao"
            intencao["acao_requerida"] = "remarcar_agendamento"
        
        # Verifica se é cancelamento
        elif any(palavra in mensagem_lower for palavra in ["cancelar", "desmarcar"]):
            intencao["tipo"] = "cancelamento"
            intencao["acao_requerida"] = "cancelar_agendamento"
        
        return intencao
    
    def _extrair_dados(self, resposta_ia: str, mensagem_original: str) -> Optional[DadosAgendamento]:
        """Extrai dados estruturados da mensagem"""
        try:
            dados = DadosAgendamento()
            
            # Extrai CPF
            cpf_match = re.search(r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b', mensagem_original)
            if cpf_match:
                dados.cpf = cpf_match.group().replace('.', '').replace('-', '')
            
            # Extrai telefone
            telefone_match = re.search(r'\((\d{2})\)\s(\d{4,5}-\d{4})', mensagem_original)
            if telefone_match:
                dados.telefone = f"({telefone_match.group(1)}) {telefone_match.group(2)}"
            else:
                telefone_match = re.search(r'(\d{2})\s?(\d{4,5}-\d{4})', mensagem_original)
                if telefone_match:
                    dados.telefone = f"({telefone_match.group(1)}) {telefone_match.group(2)}"
            
            # Extrai especialidade
            especialidades = Config.ESPECIALIDADES
            for especialidade in especialidades:
                if especialidade.lower() in mensagem_original.lower():
                    dados.especialidade = especialidade
                    break
            
            # Extrai data
            data = self._extrair_data(mensagem_original)
            if data:
                dados.data = data
            
            # Extrai hora
            hora = self._extrair_hora(mensagem_original)
            if hora:
                dados.hora = hora
            
            # Extrai nome (se mencionado)
            nome = self._extrair_nome(mensagem_original)
            if nome:
                dados.nome = nome
            
            # Verifica se tem dados suficientes
            if dados.cpf or dados.nome or dados.telefone or dados.especialidade:
                return dados
            
            return None
            
        except Exception as e:
            logger.error(f"Erro ao extrair dados: {e}")
            return None
    
    def _extrair_data(self, texto: str) -> Optional[date]:
        """Extrai data do texto usando expressões naturais"""
        try:
            texto_lower = texto.lower()
            hoje = datetime.now().date()
            
            # Expressões relativas
            if "amanhã" in texto_lower or "amanha" in texto_lower:
                return hoje + timedelta(days=1)
            
            if "depois de amanhã" in texto_lower:
                return hoje + timedelta(days=2)
            
            # Dias da semana
            dias_semana = {
                "segunda": 0, "terça": 1, "quarta": 2, "quinta": 3,
                "sexta": 4, "sábado": 5, "domingo": 6
            }
            
            for dia, numero in dias_semana.items():
                if f"próxima {dia}" in texto_lower or f"proxima {dia}" in texto_lower:
                    dias_ate_proxima = (numero - hoje.weekday()) % 7
                    if dias_ate_proxima == 0:
                        dias_ate_proxima = 7
                    return hoje + timedelta(days=dias_ate_proxima)
            
            # Datas específicas
            data_match = re.search(r'\b(\d{1,2})\s+(?:de\s+)?(janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b', texto_lower)
            if data_match:
                dia = int(data_match.group(1))
                mes_nome = data_match.group(2)
                meses = {
                    "janeiro": 1, "fevereiro": 2, "março": 3, "abril": 4,
                    "maio": 5, "junho": 6, "julho": 7, "agosto": 8,
                    "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12
                }
                mes = meses[mes_nome]
                ano = hoje.year
                if mes < hoje.month:
                    ano += 1
                return date(ano, mes, dia)
            
            # Formato DD/MM ou DD/MM/YYYY
            data_match = re.search(r'\b(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?\b', texto)
            if data_match:
                dia = int(data_match.group(1))
                mes = int(data_match.group(2))
                ano = int(data_match.group(3)) if data_match.group(3) else hoje.year
                if mes < hoje.month and not data_match.group(3):
                    ano += 1
                return date(ano, mes, dia)
            
            return None
            
        except Exception as e:
            logger.error(f"Erro ao extrair data: {e}")
            return None
    
    def _extrair_hora(self, texto: str) -> Optional[time]:
        """Extrai hora do texto"""
        try:
            texto_lower = texto.lower()
            
            # Formato HH:MM
            hora_match = re.search(r'\b(\d{1,2}):(\d{2})\b', texto)
            if hora_match:
                hora = int(hora_match.group(1))
                minuto = int(hora_match.group(2))
                return time(hora, minuto)
            
            # Formato HHh ou HH horas
            hora_match = re.search(r'\b(\d{1,2})\s*h(?:oras?)?\b', texto_lower)
            if hora_match:
                hora = int(hora_match.group(1))
                return time(hora, 0)
            
            # Expressões como "2 da tarde", "14h"
            if "da tarde" in texto_lower or "da tarde" in texto_lower:
                hora_match = re.search(r'\b(\d{1,2})\b', texto)
                if hora_match:
                    hora = int(hora_match.group(1))
                    if hora < 12:
                        hora += 12
                    return time(hora, 0)
            
            # Formato 24h simples
            hora_match = re.search(r'\b(\d{1,2})h\b', texto)
            if hora_match:
                hora = int(hora_match.group(1))
                return time(hora, 0)
            
            return None
            
        except Exception as e:
            logger.error(f"Erro ao extrair hora: {e}")
            return None
    
    def _extrair_nome(self, texto: str) -> Optional[str]:
        """Extrai nome do texto (implementação básica)"""
        # Esta é uma implementação simplificada
        # Em produção, seria necessário um NER mais sofisticado
        return None
    
    def _determinar_acao(self, intencao: Dict[str, Any], dados: Optional[DadosAgendamento]) -> Optional[TipoAcao]:
        """Determina qual ação deve ser executada"""
        if not intencao.get("acao_requerida"):
            return None
        
        acao_map = {
            "criar_agendamento": TipoAcao.CRIAR_AGENDAMENTO,
            "consultar_agendamento": TipoAcao.CONSULTAR_AGENDAMENTO,
            "remarcar_agendamento": TipoAcao.REMARCAR_AGENDAMENTO,
            "cancelar_agendamento": TipoAcao.CANCELAR_AGENDAMENTO
        }
        
        return acao_map.get(intencao["acao_requerida"])
    
    def _atualizar_contexto(self, mensagem: MensagemEntrada, dados: Optional[DadosAgendamento]) -> Dict[str, Any]:
        """Atualiza o contexto da conversa"""
        contexto = mensagem.contexto_sessao or {}
        
        if dados:
            if dados.cpf:
                contexto["cpf"] = dados.cpf
            if dados.nome:
                contexto["nome"] = dados.nome
            if dados.telefone:
                contexto["telefone"] = dados.telefone
            if dados.especialidade:
                contexto["especialidade"] = dados.especialidade
            if dados.data:
                contexto["data_preferida"] = dados.data.isoformat()
            if dados.hora:
                contexto["hora_preferida"] = dados.hora.isoformat()
        
        contexto["ultima_interacao"] = datetime.now().isoformat()
        contexto["tipo_ultima_mensagem"] = mensagem.tipo.value
        
        return contexto
    
    def _calcular_confianca(self, intencao: Dict[str, Any], dados: Optional[DadosAgendamento]) -> float:
        """Calcula o nível de confiança na interpretação"""
        confianca = 0.5  # Base
        
        # Aumenta confiança se a intenção for clara
        if intencao.get("acao_requerida"):
            confianca += 0.2
        
        # Aumenta confiança se tiver dados suficientes
        if dados:
            dados_count = sum(1 for field in [dados.cpf, dados.nome, dados.telefone, dados.especialidade, dados.data, dados.hora] if field is not None)
            confianca += min(0.3, dados_count * 0.05)
        
        return min(1.0, confianca)
