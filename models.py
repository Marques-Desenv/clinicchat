from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime, date, time
from enum import Enum

class TipoMensagem(str, Enum):
    TEXTO = "texto"
    AUDIO = "audio"
    IMAGEM = "imagem"
    DOCUMENTO = "documento"

class DadosPaciente(BaseModel):
    nome: Optional[str] = None
    cpf: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[str] = None
    data_nascimento: Optional[date] = None
    endereco: Optional[str] = None

class MensagemEntrada(BaseModel):
    id_mensagem: str
    tipo: TipoMensagem
    conteudo: str
    telefone_remetente: str
    timestamp: datetime
    dados_paciente: Optional[DadosPaciente] = None
    historico_conversa: Optional[List[Dict[str, Any]]] = None
    contexto_sessao: Optional[Dict[str, Any]] = None

class TipoAcao(str, Enum):
    CRIAR_AGENDAMENTO = "criar_agendamento"
    CONSULTAR_AGENDAMENTO = "consultar_agendamento"
    REMARCAR_AGENDAMENTO = "remarcar_agendamento"
    CANCELAR_AGENDAMENTO = "cancelar_agendamento"
    CRIAR_PACIENTE = "criar_paciente"
    CONSULTAR_HORARIOS = "consultar_horarios"
    CONSULTAR_PROFISSIONAIS = "consultar_profissionais"
    INFORMACAO_GERAL = "informacao_geral"
    ESCLARECIMENTO = "esclarecimento"

class DadosAgendamento(BaseModel):
    cpf: Optional[str] = None
    nome: Optional[str] = None
    telefone: Optional[str] = None
    especialidade: Optional[str] = None
    profissional: Optional[str] = None
    data: Optional[date] = None
    hora: Optional[time] = None
    observacoes: Optional[str] = None

class RespostaAssistente(BaseModel):
    mensagem: str = Field(..., description="Resposta em linguagem natural para o paciente")
    acao: Optional[TipoAcao] = Field(None, description="Ação que o sistema Python deve executar")
    dados: Optional[DadosAgendamento] = Field(None, description="Dados necessários para executar a ação")
    contexto_atualizado: Optional[Dict[str, Any]] = Field(None, description="Contexto atualizado da conversa")
    confianca: float = Field(1.0, description="Nível de confiança na interpretação (0.0 a 1.0)")

class Profissional(BaseModel):
    id: int
    nome: str
    especialidade: str
    crm: Optional[str] = None
    disponibilidade: Optional[List[str]] = None

class HorarioDisponivel(BaseModel):
    data: date
    hora: time
    profissional_id: int
    especialidade: str
    disponivel: bool

class Agendamento(BaseModel):
    id: Optional[int] = None
    paciente_id: int
    profissional_id: int
    data: date
    hora: time
    especialidade: str
    status: str = "confirmado"
    observacoes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
