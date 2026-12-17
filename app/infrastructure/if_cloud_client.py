import httpx
from typing import Dict, Any
from app.core.exceptions import IFCloudIntegrationException

# O BioFASS pode levar ~15-20 s para devolver o sinal; 60 s evita timeouts falsos.
BIOFASS_TIMEOUT_SECONDS = 60.0


class IFCloudIntegrationError(Exception):
    """Exceção customizada para erros de comunicação com o IF-Cloud."""
    pass


class IFCloudClient:
    def __init__(self, base_url: str = "https://if4health.charqueadas.ifsul.edu.br/biofass"):
        self.base_url = base_url.rstrip("/")

    async def get_observation(self, observation_id: str, access_token: str, minute: int) -> Dict[str, Any]:
        """
        Busca o Observation no servidor FHIR do IF-Cloud.
        """
        url = f"{self.base_url}/Observation/{observation_id}/data/{minute}"

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Accept": "application/json"
        }

        async with httpx.AsyncClient(verify=False, timeout=BIOFASS_TIMEOUT_SECONDS) as client:
            try:
                response = await client.get(url, headers=headers)

                if response.status_code == 401:
                    raise IFCloudIntegrationException("Token inválido ou expirado.", status_code=401)

                if response.status_code == 404:
                    raise IFCloudIntegrationException(f"Observation ID '{observation_id}' não encontrado.", status_code=404)

                response.raise_for_status()
                return response.json()

            except httpx.RequestError as exc:
                raise IFCloudIntegrationException(
                    f"Servidor inacessível ou timeout: {type(exc).__name__} {exc}".strip(),
                    status_code=502,
                )

    async def get_observation_range(self, observation_id: str, access_token: str, start: int, end: int) -> Dict[str, Any]:
        """
        Busca o sinal de ECG em um intervalo (start/end) no IF-Cloud.
        """
        url = f"{self.base_url}/Observation/{observation_id}/data/{start}/{end}"
        headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}

        async with httpx.AsyncClient(verify=False, timeout=BIOFASS_TIMEOUT_SECONDS) as client:
            try:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                return response.json()
            except httpx.RequestError as exc:
                raise IFCloudIntegrationException(f"Erro no range {start}-{end}: {type(exc).__name__} {exc}".strip())

    async def get_observation_resource(self, observation_id: str, access_token: str) -> Dict[str, Any]:
        """
        Busca o recurso Observation completo (metadados).
        """
        url = f"{self.base_url}/Observation/{observation_id}"
        headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}

        async with httpx.AsyncClient(verify=False, timeout=BIOFASS_TIMEOUT_SECONDS) as client:
            try:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                return response.json()
            except httpx.RequestError as exc:
                raise IFCloudIntegrationException(f"Erro ao buscar recurso completo: {type(exc).__name__} {exc}".strip())