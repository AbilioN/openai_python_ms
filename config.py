import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Configurações do Laravel
    LARAVEL_BASE_URL = os.getenv('LARAVEL_BASE_URL', 'http://localhost:8000')
    LARAVEL_API_TOKEN = os.getenv('LARAVEL_API_TOKEN', '')
    
    # Configurações do Redis (Docker do Laravel)
    REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')  # localhost se acessando de fora do Docker
    REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))     # Porta mapeada do Docker
    REDIS_DB = int(os.getenv('REDIS_DB', 0))
    REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)
    
    # Configurações dos Jobs
    JOB_QUEUE_NAME = os.getenv('JOB_QUEUE_NAME', 'default')
    JOB_RETRY_ATTEMPTS = int(os.getenv('JOB_RETRY_ATTEMPTS', 3))
    JOB_RETRY_DELAY = int(os.getenv('JOB_RETRY_DELAY', 60))
    
    # Configurações do Worker
    WORKER_CONCURRENCY = int(os.getenv('WORKER_CONCURRENCY', 4))
    WORKER_MAX_TASKS_PER_CHILD = int(os.getenv('WORKER_MAX_TASKS_PER_CHILD', 1000))
