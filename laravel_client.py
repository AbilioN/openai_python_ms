import requests
import json
import time
from typing import Dict, Any, Optional
from config import Config

class LaravelClient:
    """
    Cliente Python para comunicação com servidor Laravel
    """
    
    def __init__(self, base_url: str = None, api_token: str = None):
        self.base_url = base_url or Config.LARAVEL_BASE_URL
        self.api_token = api_token or Config.LARAVEL_API_TOKEN
        self.session = requests.Session()
        
        if self.api_token:
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_token}',
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            })
    
    def dispatch_job(self, job_class: str, data: Dict[str, Any] = None, 
                     queue: str = None, delay: int = 0) -> Dict[str, Any]:
        """
        Despacha um job para o Laravel
        
        Args:
            job_class: Nome da classe do job no Laravel
            data: Dados para o job
            queue: Nome da fila (opcional)
            delay: Delay em segundos (opcional)
        
        Returns:
            Resposta da API do Laravel
        """
        endpoint = f"{self.base_url}/api/jobs/dispatch"
        
        payload = {
            'job_class': job_class,
            'data': data or {},
            'queue': queue or Config.JOB_QUEUE_NAME
        }
        
        if delay > 0:
            payload['delay'] = delay
        
        try:
            response = self.session.post(endpoint, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro ao despachar job: {str(e)}")
    
    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """
        Obtém o status de um job
        
        Args:
            job_id: ID do job no Laravel
        
        Returns:
            Status do job
        """
        endpoint = f"{self.base_url}/api/jobs/{job_id}/status"
        
        try:
            response = self.session.get(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro ao obter status do job: {str(e)}")
    
    def cancel_job(self, job_id: str) -> Dict[str, Any]:
        """
        Cancela um job
        
        Args:
            job_id: ID do job no Laravel
        
        Returns:
            Resposta da API
        """
        endpoint = f"{self.base_url}/api/jobs/{job_id}/cancel"
        
        try:
            response = self.session.delete(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro ao cancelar job: {str(e)}")
    
    def get_queue_status(self, queue: str = None) -> Dict[str, Any]:
        """
        Obtém o status de uma fila
        
        Args:
            queue: Nome da fila (opcional)
        
        Returns:
            Status da fila
        """
        queue_name = queue or Config.JOB_QUEUE_NAME
        endpoint = f"{self.base_url}/api/queues/{queue_name}/status"
        
        try:
            response = self.session.get(endpoint)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro ao obter status da fila: {str(e)}")
    
    def health_check(self) -> bool:
        """
        Verifica se o servidor Laravel está funcionando
        
        Returns:
            True se estiver funcionando, False caso contrário
        """
        try:
            response = self.session.get(f"{self.base_url}/api/health")
            return response.status_code == 200
        except:
            return False
