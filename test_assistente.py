#!/usr/bin/env python3
"""
Testes para o Assistente Virtual Macro Odontologia
"""

import unittest
from unittest.mock import Mock, patch
from datetime import datetime, date, time, timedelta
from models import MensagemEntrada, TipoMensagem, DadosPaciente
from assistente_ia import AssistenteIA
from clinicorp_client import ClinicorpClient

class TestAssistenteIA(unittest.TestCase):
    """Testes para a classe AssistenteIA"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.assistente = AssistenteIA()
        
        # Mock da mensagem de teste
        self.mensagem_teste = MensagemEntrada(
            id_mensagem="test_001",
            tipo=TipoMensagem.TEXTO,
            conteudo="Quero marcar uma consulta de ortodontia",
            telefone_remetente="5511999999999",
            timestamp=datetime.now()
        )
    
    def test_classificacao_agendamento(self):
        """Testa classificação de mensagens de agendamento"""
        tipos = [
            "Quero agendar uma consulta",
            "Preciso marcar horário",
            "Gostaria de marcar uma consulta",
            "Agendamento para amanhã"
        ]
        
        for mensagem in tipos:
            tipo = self.assistente._classificar_interacao(mensagem)
            self.assertEqual(tipo, "agendamento", f"Falhou para: {mensagem}")
    
    def test_classificacao_consulta(self):
        """Testa classificação de mensagens de consulta"""
        tipos = [
            "Quero verificar meu agendamento",
            "Qual o status da minha consulta?",
            "Preciso consultar horários",
            "Verificar disponibilidade"
        ]
        
        for mensagem in tipos:
            tipo = self.assistente._classificar_interacao(mensagem)
            self.assertEqual(tipo, "consulta", f"Falhou para: {mensagem}")
    
    def test_classificacao_informacao(self):
        """Testa classificação de mensagens de informação"""
        tipos = [
            "Qual o horário de funcionamento?",
            "Onde fica a clínica?",
            "Quais formas de pagamento aceitam?",
            "Preços das consultas"
        ]
        
        for mensagem in tipos:
            tipo = self.assistente._classificar_interacao(mensagem)
            self.assertEqual(tipo, "informacao", f"Falhou para: {mensagem}")
    
    def test_extrair_data_amanha(self):
        """Testa extração de data 'amanhã'"""
        texto = "Quero marcar para amanhã"
        data = self.assistente._extrair_data(texto)
        
        self.assertIsNotNone(data)
        self.assertEqual(data, date.today() + timedelta(days=1))
    
    def test_extrair_data_proxima_segunda(self):
        """Testa extração de data 'próxima segunda'"""
        texto = "Quero marcar para a próxima segunda"
        data = self.assistente._extrair_data(texto)
        
        self.assertIsNotNone(data)
        # Verifica se é uma segunda-feira futura
        self.assertEqual(data.weekday(), 0)
        self.assertGreater(data, date.today())
    
    def test_extrair_data_formato_dd_mm(self):
        """Testa extração de data no formato DD/MM"""
        texto = "Quero marcar para 15/08"
        data = self.assistente._extrair_data(texto)
        
        self.assertIsNotNone(data)
        self.assertEqual(data.day, 15)
        self.assertEqual(data.month, 8)
    
    def test_extrair_hora_formato_hh_mm(self):
        """Testa extração de hora no formato HH:MM"""
        texto = "Quero marcar para 14:30"
        hora = self.assistente._extrair_hora(texto)
        
        self.assertIsNotNone(hora)
        self.assertEqual(hora.hour, 14)
        self.assertEqual(hora.minute, 30)
    
    def test_extrair_hora_formato_hh(self):
        """Testa extração de hora no formato HHh"""
        texto = "Quero marcar para 14h"
        hora = self.assistente._extrair_hora(texto)
        
        self.assertIsNotNone(hora)
        self.assertEqual(hora.hour, 14)
        self.assertEqual(hora.minute, 0)
    
    def test_extrair_cpf(self):
        """Testa extração de CPF"""
        texto = "Meu CPF é 123.456.789-00"
        dados = self.assistente._extrair_dados(texto, texto)
        
        self.assertIsNotNone(dados)
        self.assertEqual(dados.cpf, "12345678900")
    
    def test_extrair_telefone(self):
        """Testa extração de telefone"""
        texto = "Meu telefone é (11) 99999-9999"
        dados = self.assistente._extrair_dados(texto, texto)
        
        self.assertIsNotNone(dados)
        self.assertEqual(dados.telefone, "(11) 99999-9999")
    
    def test_extrair_especialidade(self):
        """Testa extração de especialidade"""
        texto = "Quero consulta de ortodontia"
        dados = self.assistente._extrair_dados(texto, texto)
        
        self.assertIsNotNone(dados)
        self.assertEqual(dados.especialidade, "Ortodontia")

class TestClinicorpClient(unittest.TestCase):
    """Testes para a classe ClinicorpClient"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.client = ClinicorpClient()
    
    @patch('requests.get')
    def test_buscar_paciente_sucesso(self, mock_get):
        """Testa busca de paciente com sucesso"""
        # Mock da resposta da API
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": 123,
            "nome": "João da Silva",
            "cpf": "12345678900"
        }
        mock_get.return_value = mock_response
        
        resultado = self.client.buscar_paciente("12345678900")
        
        self.assertIsNotNone(resultado)
        self.assertEqual(resultado["nome"], "João da Silva")
        self.assertEqual(resultado["cpf"], "12345678900")
    
    @patch('requests.get')
    def test_buscar_paciente_nao_encontrado(self, mock_get):
        """Testa busca de paciente não encontrado"""
        # Mock da resposta da API
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        resultado = self.client.buscar_paciente("99999999999")
        
        self.assertIsNone(resultado)
    
    @patch('requests.post')
    def test_criar_paciente_sucesso(self, mock_post):
        """Testa criação de paciente com sucesso"""
        # Mock da resposta da API
        mock_response = Mock()
        mock_response.status_code = 201
        mock_response.json.return_value = {
            "id": 124,
            "nome": "Maria Santos",
            "cpf": "98765432100"
        }
        mock_post.return_value = mock_response
        
        dados_paciente = {
            "nome": "Maria Santos",
            "cpf": "98765432100",
            "telefone": "(11) 88888-8888"
        }
        
        resultado = self.client.criar_paciente(dados_paciente)
        
        self.assertIsNotNone(resultado)
        self.assertEqual(resultado["nome"], "Maria Santos")
        self.assertEqual(resultado["id"], 124)

class TestIntegracao(unittest.TestCase):
    """Testes de integração entre componentes"""
    
    def setUp(self):
        """Configuração inicial para cada teste"""
        self.assistente = AssistenteIA()
        self.client = ClinicorpClient()
    
    def test_fluxo_completo_agendamento(self):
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
        resposta = self.assistente.processar_mensagem(mensagem)
        
        # Verifica se a resposta foi gerada
        self.assertIsNotNone(resposta)
        self.assertIsNotNone(resposta.mensagem)
        
        # Verifica se a ação foi identificada
        if resposta.acao:
            self.assertIn(resposta.acao, [
                "criar_agendamento",
                "consultar_agendamento",
                "remarcar_agendamento",
                "cancelar_agendamento"
            ])

def run_tests():
    """Executa todos os testes"""
    # Configura logging para testes
    import logging
    logging.basicConfig(level=logging.WARNING)
    
    # Executa os testes
    unittest.main(verbosity=2)

if __name__ == "__main__":
    run_tests()
