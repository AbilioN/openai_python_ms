import json
import time
from typing import Dict, Any, Optional
from laravel_client import LaravelClient
from job_worker import process_laravel_job, health_check
from config import Config

class JobDispatcher:
    """
    Despachador de jobs que pode enviar para Laravel ou processar localmente
    """
    
    def __init__(self, laravel_client: LaravelClient = None):
        self.laravel_client = laravel_client or LaravelClient()
        self.local_jobs = []
    
    def dispatch_to_laravel(self, job_type: str, payload: Dict[str, Any], 
                           queue: str = None, delay: int = 0) -> Dict[str, Any]:
        """
        Despacha um job para o servidor Laravel
        
        Args:
            job_type: Tipo do job (email, notification, data_processing, etc.)
            payload: Dados do job
            queue: Nome da fila (opcional)
            delay: Delay em segundos (opcional)
        
        Returns:
            Resposta do Laravel
        """
        try:
            # Verificar se o Laravel está disponível
            if not self.laravel_client.health_check():
                raise Exception("Servidor Laravel não está disponível")
            
            # Preparar dados do job
            job_data = {
                'type': job_type,
                'payload': payload,
                'timestamp': time.time(),
                'source': 'python_dispatcher'
            }
            
            # Despachar para o Laravel
            response = self.laravel_client.dispatch_job(
                job_class=f"App\\Jobs\\{job_type.capitalize()}Job",
                data=job_data,
                queue=queue,
                delay=delay
            )
            
            print(f"Job despachado para Laravel: {response}")
            return response
            
        except Exception as e:
            print(f"Erro ao despachar job para Laravel: {str(e)}")
            # Fallback: processar localmente
            return self.process_locally(job_type, payload)
    
    def process_locally(self, job_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processa um job localmente usando Celery
        
        Args:
            job_type: Tipo do job
            payload: Dados do job
        
        Returns:
            Resultado do processamento
        """
        try:
            job_data = {
                'type': job_type,
                'payload': payload,
                'job_id': f"local_{int(time.time())}",
                'timestamp': time.time(),
                'source': 'python_local'
            }
            
            # Adicionar à lista de jobs locais
            self.local_jobs.append(job_data)
            
            # Processar usando Celery
            task = process_laravel_job.delay(job_data)
            
            print(f"Job processado localmente: {task.id}")
            return {
                'status': 'processing',
                'task_id': task.id,
                'job_id': job_data['job_id'],
                'source': 'local'
            }
            
        except Exception as e:
            print(f"Erro ao processar job localmente: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'source': 'local'
            }
    
    def get_job_status(self, job_id: str, source: str = 'laravel') -> Dict[str, Any]:
        """
        Obtém o status de um job
        
        Args:
            job_id: ID do job
            source: Fonte do job ('laravel' ou 'local')
        
        Returns:
            Status do job
        """
        if source == 'laravel':
            return self.laravel_client.get_job_status(job_id)
        else:
            # Buscar na lista de jobs locais
            for job in self.local_jobs:
                if job.get('job_id') == job_id:
                    return {
                        'status': 'found',
                        'job': job
                    }
            return {'status': 'not_found'}
    
    def cancel_job(self, job_id: str, source: str = 'laravel') -> Dict[str, Any]:
        """
        Cancela um job
        
        Args:
            job_id: ID do job
            source: Fonte do job ('laravel' ou 'local')
        
        Returns:
            Resultado da operação
        """
        if source == 'laravel':
            return self.laravel_client.cancel_job(job_id)
        else:
            # Remover da lista de jobs locais
            self.local_jobs = [job for job in self.local_jobs if job.get('job_id') != job_id]
            return {'status': 'cancelled', 'source': 'local'}
    
    def get_queue_status(self, queue: str = None) -> Dict[str, Any]:
        """
        Obtém o status de uma fila
        
        Args:
            queue: Nome da fila
        
        Returns:
            Status da fila
        """
        try:
            laravel_status = self.laravel_client.get_queue_status(queue)
            return {
                'laravel': laravel_status,
                'local_jobs_count': len(self.local_jobs)
            }
        except Exception as e:
            return {
                'laravel': {'error': str(e)},
                'local_jobs_count': len(self.local_jobs)
            }
    
    def health_check(self) -> Dict[str, Any]:
        """
        Verifica a saúde do sistema
        
        Returns:
            Status de saúde
        """
        laravel_health = self.laravel_client.health_check()
        
        # Verificar Celery local
        try:
            celery_task = health_check.delay()
            celery_health = celery_task.get(timeout=5)
        except Exception as e:
            celery_health = {'error': str(e)}
        
        return {
            'laravel': laravel_health,
            'celery': celery_health,
            'local_jobs': len(self.local_jobs),
            'timestamp': time.time()
        }
    
    def list_local_jobs(self) -> list:
        """
        Lista todos os jobs locais
        
        Returns:
            Lista de jobs locais
        """
        return self.local_jobs.copy()
