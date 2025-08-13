import pytest
from unittest.mock import AsyncMock, patch
from datetime import datetime, date, time, timedelta
from models import MensagemEntrada, TipoMensagem, DadosAgendamento
from assistente_ia import AssistenteIA
from clinicorp_client import ClinicorpClient

@pytest.fixture
def assistente():
    return AssistenteIA()

@pytest.fixture
def clinicorp_client():
    return ClinicorpClient()

class TestAssistenteIA:
    """Testes para a classe AssistenteIA"""

    def test_classificacao_agendamento(self, assistente):
        """Testa classificação de mensagens de agendamento"""
        tipos = [
            "Quero agendar uma consulta",
            "Preciso marcar horário",
            "Gostaria de marcar uma consulta",
            "Agendamento para amanhã"
        ]
        
        for mensagem in tipos:
            tipo = assistente._classificar_interacao(mensagem)
            assert tipo == "agendamento", f"Falhou para: {mensagem}"
    
    def test_classificacao_consulta(self, assistente):
        """Testa classificação de mensagens de consulta"""
        tipos = [
            "Quero verificar meu agendamento",
            "Qual o status da minha consulta?",
            "Preciso consultar horários",
            "Verificar disponibilidade"
        ]
        
        for mensagem in tipos:
            tipo = assistente._classificar_interacao(mensagem)
            assert tipo == "consulta", f"Falhou para: {mensagem}"
    
    def test_classificacao_informacao(self, assistente):
        """Testa classificação de mensagens de informação"""
        tipos = [
            "Qual o horário de funcionamento?",
            "Onde fica a clínica?",
            "Quais formas de pagamento aceitam?",
            "Preços das consultas"
        ]
        
        for mensagem in tipos:
            tipo = assistente._classificar_interacao(mensagem)
            assert tipo == "informacao", f"Falhou para: {mensagem}"
    
    def test_extrair_data_amanha(self, assistente):
        """Testa extração de data 'amanhã'"""
        texto = "Quero marcar para amanhã"
        data = assistente._extrair_data(texto)
        
        assert data is not None
        assert data == date.today() + timedelta(days=1)
    
    def test_extrair_data_proxima_segunda(self, assistente):
        """Testa extração de data 'próxima segunda'"""
        texto = "Quero marcar para a próxima segunda"
        data = assistente._extrair_data(texto)
        
        assert data is not None
        # Verifica se é uma segunda-feira futura
        assert data.weekday() == 0
        assert data > date.today()

    def test_extrair_data_formato_dd_mm(self, assistente):
        """Testa extração de data no formato DD/MM"""
        texto = "Quero marcar para 15/08"
        data = assistente._extrair_data(texto)
        
        assert data is not None
        assert data.day == 15
        assert data.month == 8
    
    def test_extrair_hora_formato_hh_mm(self, assistente):
        """Testa extração de hora no formato HH:MM"""
        texto = "Quero marcar para 14:30"
        hora = assistente._extrair_hora(texto)
        
        assert hora is not None
        assert hora.hour == 14
        assert hora.minute == 30
    
    def test_extrair_hora_formato_hh(self, assistente):
        """Testa extração de hora no formato HHh"""
        texto = "Quero marcar para 14h"
        hora = assistente._extrair_hora(texto)
        
        assert hora is not None
        assert hora.hour == 14
        assert hora.minute == 0
    
    def test_extrair_cpf(self, assistente):
        """Testa extração de CPF"""
        texto = "Meu CPF é 123.456.789-00"
        dados = assistente._extrair_dados(texto, texto)
        
        assert dados is not None
        assert dados.cpf == "12345678900"
    
    def test_extrair_telefone(self, assistente):
        """Testa extração de telefone"""
        texto = "Meu telefone é (11) 99999-9999"
        dados = assistente._extrair_dados(texto, texto)
        
        assert dados is not None
        assert dados.telefone == "(11) 99999-9999"
    
    def test_extrair_especialidade(self, assistente):
        """Testa extração de especialidade"""
        texto = "Quero consulta de ortodontia"
        dados = assistente._extrair_dados(texto, texto)
        
        assert dados is not None
        assert dados.especialidade == "Ortodontia"

class TestClinicorpClient:
    """Testes para a classe ClinicorpClient"""

    @pytest.mark.asyncio
    @patch('clinicorp_client.ClinicorpClient._make_request', new_callable=AsyncMock)
    async def test_buscar_paciente_sucesso(self, mock_make_request, clinicorp_client):
        """Testa busca de paciente com sucesso"""
        mock_make_request.return_value = {
            "id": 123,
            "nome": "João da Silva",
            "cpf": "12345678900"
        }
        
        resultado = await clinicorp_client.buscar_paciente("12345678900")
        
        assert resultado is not None
        assert resultado["nome"] == "João da Silva"
        assert resultado["cpf"] == "12345678900"

    @pytest.mark.asyncio
    @patch('clinicorp_client.ClinicorpClient._make_request', new_callable=AsyncMock)
    async def test_buscar_paciente_nao_encontrado(self, mock_make_request, clinicorp_client):
        """Testa busca de paciente não encontrado"""
        mock_make_request.return_value = None
        
        resultado = await clinicorp_client.buscar_paciente("99999999999")
        
        assert resultado is None

    @pytest.mark.asyncio
    @patch('clinicorp_client.ClinicorpClient._make_request', new_callable=AsyncMock)
    async def test_criar_paciente_sucesso(self, mock_make_request, clinicorp_client):
        """Testa criação de paciente com sucesso"""
        mock_make_request.return_value = {
            "id": 124,
            "nome": "Maria Santos",
            "cpf": "98765432100"
        }
        
        dados_paciente = {
            "nome": "Maria Santos",
            "cpf": "98765432100",
            "telefone": "(11) 88888-8888"
        }
        
        resultado = await clinicorp_client.criar_paciente(dados_paciente)
        
        assert resultado is not None
        assert resultado["nome"] == "Maria Santos"
        assert resultado["id"] == 124

class TestIntegracao:
    """Testes de integração entre componentes"""

    @pytest.mark.asyncio
    async def test_fluxo_completo_agendamento(self, assistente, clinicorp_client):
        """Testa fluxo completo de agendamento"""
        # Mensagem do paciente
        mensagem = MensagemEntrada(
            id_mensagem="test_002",
            tipo=TipoMensagem.TEXTO,
            conteudo="Quero marcar consulta de ortodontia para amanhã às 14h",
            telefone_remetente="5511999999999",
            timestamp=datetime.now()
        )
        
        # Processa com IA
        with patch.object(assistente, '_gerar_resposta_ia', new_callable=AsyncMock) as mock_gerar_resposta:
            mock_gerar_resposta.return_value = "Claro, agendamento para ortodontia amanhã às 14h. Pode me confirmar seu CPF?"
            resposta = await assistente.processar_mensagem(mensagem)
        
        # Verifica se a resposta foi gerada
        assert resposta is not None
        assert resposta.mensagem is not None
        
        # Verifica se a ação foi identificada
        if resposta.acao:
            assert resposta.acao.value in [
                "criar_agendamento",
                "consultar_agendamento",
                "remarcar_agendamento",
                "cancelar_agendamento"
            ]
