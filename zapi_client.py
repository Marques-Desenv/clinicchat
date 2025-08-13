import httpx
from typing import Optional, Dict, Any
import logging

from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ZAPIClient:
    def __init__(self):
        self.base_url = Config.ZAPI_URL
        self.client_id = Config.ZAPI_CLIENT_ID
        self.token = Config.ZAPI_TOKEN

        if not self.client_id or not self.token:
            logger.warning("Z-API client_id ou token não configurado")

        self.headers = {
            "Content-Type": "application/json",
            "Client-Id": self.client_id,
            "Authorization": f"Bearer {self.token}"
        }

    async def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Optional[Dict]:
        """Faz requisição para a API do Z-API"""
        async with httpx.AsyncClient() as client:
            try:
                url = f"{self.base_url}/{endpoint}"

                if method.upper() == "POST":
                    response = await client.post(url, headers=self.headers, json=data)
                else:
                    logger.error(f"Método HTTP não suportado: {method}")
                    return None

                if response.status_code in [200, 201]:
                    return response.json()
                else:
                    logger.error(f"Erro na API Z-API: {response.status_code} - {response.text}")
                    return None

            except httpx.RequestError as e:
                logger.error(f"Erro na requisição Z-API: {e}")
                return None
            except Exception as e:
                logger.error(f"Erro inesperado no Z-API client: {e}")
                return None

    async def enviar_mensagem(self, telefone: str, mensagem: str) -> Optional[Dict]:
        """Envia uma mensagem de texto para um número de telefone."""
        endpoint = "messages"
        payload = {
            "phone": telefone,
            "message": mensagem
        }
        return await self._make_request("POST", endpoint, payload)
