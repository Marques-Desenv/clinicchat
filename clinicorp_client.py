import httpx
import json
from typing import List, Optional, Dict, Any
from datetime import date, time, datetime
from models import Profissional, HorarioDisponivel, Agendamento, DadosAgendamento
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClinicorpClient:
    def __init__(self):
        self.base_url = Config.CLINICORP_API_URL
        self.api_key = Config.CLINICORP_API_KEY
        self.clinic_id = Config.CLINICORP_CLINIC_ID
        
        if not self.api_key:
            logger.warning("CLINICORP_API_KEY não configurada")
        
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
    
    async def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Optional[Dict]:
        """Faz requisição para a API do Clinicorp"""
        async with httpx.AsyncClient() as client:
            try:
                url = f"{self.base_url}/{endpoint}"

                if method.upper() == "GET":
                    response = await client.get(url, headers=self.headers, params=data)
                elif method.upper() == "POST":
                    response = await client.post(url, headers=self.headers, json=data)
                elif method.upper() == "PUT":
                    response = await client.put(url, headers=self.headers, json=data)
                elif method.upper() == "DELETE":
                    response = await client.delete(url, headers=self.headers)
                else:
                    logger.error(f"Método HTTP não suportado: {method}")
                    return None

                if response.status_code in [200, 201]:
                    return response.json()
                elif response.status_code == 404:
                    logger.warning(f"Recurso não encontrado: {endpoint}")
                    return None
                else:
                    logger.error(f"Erro na API: {response.status_code} - {response.text}")
                    return None

            except httpx.RequestError as e:
                logger.error(f"Erro na requisição: {e}")
                return None
            except Exception as e:
                logger.error(f"Erro inesperado: {e}")
                return None
    
    async def buscar_paciente(self, cpf: str) -> Optional[Dict]:
        """Busca paciente por CPF"""
        return await self._make_request("GET", f"pacientes/buscar", {"cpf": cpf})
    
    async def criar_paciente(self, dados_paciente: Dict[str, Any]) -> Optional[Dict]:
        """Cria novo paciente"""
        return await self._make_request("POST", "pacientes", dados_paciente)
    
    async def listar_profissionais(self, especialidade: Optional[str] = None) -> List[Profissional]:
        """Lista profissionais disponíveis"""
        params = {}
        if especialidade:
            params["especialidade"] = especialidade
            
        response = await self._make_request("GET", "profissionais", params)
        
        if response and "data" in response:
            return [Profissional(**prof) for prof in response["data"]]
        return []
    
    async def verificar_horarios_disponiveis(self, data: date, especialidade: str, profissional_id: Optional[int] = None) -> List[HorarioDisponivel]:
        """Verifica horários disponíveis para uma data e especialidade"""
        params = {
            "data": data.strftime("%Y-%m-%d"),
            "especialidade": especialidade
        }
        
        if profissional_id:
            params["profissional_id"] = profissional_id
            
        response = await self._make_request("GET", "horarios/disponiveis", params)
        
        if response and "data" in response:
            return [HorarioDisponivel(**horario) for horario in response["data"]]
        return []
    
    async def criar_agendamento(self, dados: DadosAgendamento) -> Optional[Dict]:
        """Cria novo agendamento"""
        # Primeiro, busca ou cria o paciente
        paciente = None
        if dados.cpf:
            paciente = await self.buscar_paciente(dados.cpf)
        
        if not paciente:
            # Cria novo paciente
            dados_paciente = {
                "nome": dados.nome,
                "cpf": dados.cpf,
                "telefone": dados.telefone
            }
            paciente = await self.criar_paciente(dados_paciente)
            
            if not paciente:
                logger.error("Não foi possível criar o paciente")
                return None
        
        # Busca o profissional
        profissionais = await self.listar_profissionais(dados.especialidade)
        if not profissionais:
            logger.error(f"Nenhum profissional encontrado para {dados.especialidade}")
            return None
        
        profissional_id = profissionais[0].id
        if dados.profissional:
            for prof in profissionais:
                if dados.profissional.lower() in prof.nome.lower():
                    profissional_id = prof.id
                    break
        
        # Cria o agendamento
        agendamento_data = {
            "paciente_id": paciente["id"],
            "profissional_id": profissional_id,
            "data": dados.data.strftime("%Y-%m-%d") if dados.data else None,
            "hora": dados.hora.strftime("%H:%M") if dados.hora else None,
            "especialidade": dados.especialidade,
            "observacoes": dados.observacoes
        }
        
        return await self._make_request("POST", "agendamentos", agendamento_data)
    
    async def consultar_agendamento(self, cpf: str, data_inicio: Optional[date] = None, data_fim: Optional[date] = None) -> List[Dict]:
        """Consulta agendamentos de um paciente"""
        params = {"cpf": cpf}
        
        if data_inicio:
            params["data_inicio"] = data_inicio.strftime("%Y-%m-%d")
        if data_fim:
            params["data_fim"] = data_fim.strftime("%Y-%m-%d")
            
        response = await self._make_request("GET", "agendamentos/consultar", params)
        
        if response and "data" in response:
            return response["data"]
        return []
    
    async def remarcar_agendamento(self, agendamento_id: int, nova_data: date, nova_hora: time) -> Optional[Dict]:
        """Remarca um agendamento existente"""
        dados = {
            "data": nova_data.strftime("%Y-%m-%d"),
            "hora": nova_hora.strftime("%H:%M")
        }
        
        return await self._make_request("PUT", f"agendamentos/{agendamento_id}", dados)
    
    async def cancelar_agendamento(self, agendamento_id: int) -> bool:
        """Cancela um agendamento"""
        response = await self._make_request("DELETE", f"agendamentos/{agendamento_id}")
        return response is not None
    
    async def obter_informacoes_clinica(self) -> Optional[Dict]:
        """Obtém informações gerais da clínica"""
        return await self._make_request("GET", f"clinicas/{self.clinic_id}")
