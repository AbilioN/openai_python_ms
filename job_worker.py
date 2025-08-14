from celery import Celery
from celery.utils.log import get_task_logger
import json
import time
from typing import Dict, Any
from config import Config

# Configuração do Celery
celery_app = Celery(
    'laravel_job_worker',
    broker=f'redis://{Config.REDIS_HOST}:{Config.REDIS_PORT}/{Config.REDIS_DB}',
    backend=f'redis://{Config.REDIS_HOST}:{Config.REDIS_PORT}/{Config.REDIS_DB}'
)

# Configurações do Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutos
    task_soft_time_limit=25 * 60,  # 25 minutos
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=Config.WORKER_MAX_TASKS_PER_CHILD,
    worker_concurrency=Config.WORKER_CONCURRENCY,
)

logger = get_task_logger(__name__)

@celery_app.task(bind=True, max_retries=Config.JOB_RETRY_ATTEMPTS)
def process_laravel_job(self, job_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Task principal para processar jobs do Laravel
    
    Args:
        job_data: Dados do job enviado pelo Laravel
    
    Returns:
        Resultado do processamento
    """
    try:
        logger.info(f"Processando job: {job_data.get('job_id', 'unknown')}")
        
        # Extrair informações do job
        job_type = job_data.get('type', 'default')
        payload = job_data.get('payload', {})
        
        # Processar baseado no tipo do job
        if job_type == 'email':
            result = process_email_job(payload)
        elif job_type == 'notification':
            result = process_notification_job(payload)
        elif job_type == 'data_processing':
            result = process_data_processing_job(payload)
        else:
            result = process_default_job(payload)
        
        logger.info(f"Job {job_data.get('job_id', 'unknown')} processado com sucesso")
        return {
            'status': 'completed',
            'result': result,
            'job_id': job_data.get('job_id'),
            'processed_at': time.time()
        }
        
    except Exception as exc:
        logger.error(f"Erro ao processar job {job_data.get('job_id', 'unknown')}: {str(exc)}")
        
        # Tentar novamente se ainda não excedeu o limite
        if self.request.retries < Config.JOB_RETRY_ATTEMPTS:
            logger.info(f"Tentando novamente em {Config.JOB_RETRY_DELAY} segundos...")
            raise self.retry(countdown=Config.JOB_RETRY_DELAY, exc=exc)
        else:
            logger.error(f"Job {job_data.get('job_id', 'unknown')} falhou após {Config.JOB_RETRY_ATTEMPTS} tentativas")
            return {
                'status': 'failed',
                'error': str(exc),
                'job_id': job_data.get('job_id'),
                'failed_at': time.time()
            }

def process_email_job(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Processa jobs de email"""
    logger.info(f"Processando job de email para: {payload.get('to')}")
    
    # Simular processamento de email
    time.sleep(2)
    
    return {
        'email_sent': True,
        'recipient': payload.get('to'),
        'subject': payload.get('subject'),
        'message_id': f"email_{int(time.time())}"
    }

def process_notification_job(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Processa jobs de notificação"""
    logger.info(f"Processando job de notificação para: {payload.get('user_id')}")
    
    # Simular processamento de notificação
    time.sleep(1)
    
    return {
        'notification_sent': True,
        'user_id': payload.get('user_id'),
        'message': payload.get('message'),
        'notification_id': f"notif_{int(time.time())}"
    }

def process_data_processing_job(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Processa jobs de processamento de dados"""
    logger.info(f"Processando job de dados: {payload.get('operation')}")
    
    # Simular processamento de dados
    time.sleep(3)
    
    return {
        'data_processed': True,
        'operation': payload.get('operation'),
        'input_size': payload.get('input_size', 0),
        'output_size': payload.get('input_size', 0) * 2,
        'processing_time': 3
    }

def process_default_job(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Processa jobs padrão"""
    logger.info(f"Processando job padrão com payload: {payload}")
    
    # Simular processamento
    time.sleep(1)
    
    return {
        'processed': True,
        'payload': payload,
        'timestamp': time.time()
    }

@celery_app.task
def health_check() -> Dict[str, Any]:
    """Task para verificar a saúde do worker"""
    return {
        'status': 'healthy',
        'worker_id': celery_app.conf.worker_hostname,
        'timestamp': time.time(),
        'memory_usage': 'OK',
        'cpu_usage': 'OK'
    }

if __name__ == '__main__':
    # Iniciar o worker
    celery_app.start()
