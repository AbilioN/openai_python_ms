# Sistema de Jobs Python-Laravel

Um sistema completo em Python para comunicação com servidores Laravel através de jobs, com suporte a processamento local como fallback.

## 🚀 Funcionalidades

- **Cliente Laravel**: Comunicação HTTP com servidor Laravel
- **Worker Python**: Processamento de jobs usando Celery
- **Despachador Inteligente**: Envia jobs para Laravel ou processa localmente
- **Fallback Automático**: Se Laravel estiver indisponível, processa localmente
- **Monitoramento**: Status de jobs, filas e saúde do sistema
- **Configurável**: Variáveis de ambiente para todas as configurações
- **Docker Ready**: Pronto para usar com Redis do Docker do Laravel

## 📋 Pré-requisitos

- Python 3.8+
- Docker e Docker Compose (para Laravel)
- Redis Server (rodando no Docker do Laravel)
- Servidor Laravel com API de jobs configurada

## 🛠️ Instalação

1. **Clone o repositório:**
```bash
git clone <seu-repositorio>
cd openai_python_ms
```

2. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

3. **Configure as variáveis de ambiente:**
```bash
cp env.example .env
# Edite o arquivo .env com suas configurações
```

4. **Configure o Laravel + Redis:**
```bash
# Se o Laravel estiver rodando no Docker
docker-compose up -d

# Ou use o script de ajuda
./docker_helpers.sh start
```

## ⚙️ Configuração

### Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|---------|
| `LARAVEL_BASE_URL` | URL base do servidor Laravel | `http://localhost:8000` |
| `LARAVEL_API_TOKEN` | Token de autenticação para Laravel | - |
| `REDIS_HOST` | Host do Redis (Docker) | `localhost` |
| `REDIS_PORT` | Porta do Redis (Docker) | `6379` |
| `REDIS_DB` | Database do Redis | `0` |
| `JOB_QUEUE_NAME` | Nome da fila padrão | `default` |
| `WORKER_CONCURRENCY` | Número de workers simultâneos | `4` |

### Configuração do Laravel

O servidor Laravel deve ter as seguintes rotas de API configuradas:

```php
// routes/api.php
Route::prefix('jobs')->group(function () {
    Route::post('/dispatch', [JobController::class, 'dispatch']);
    Route::get('/{id}/status', [JobController::class, 'status']);
    Route::delete('/{id}/cancel', [JobController::class, 'cancel']);
});

Route::prefix('queues')->group(function () {
    Route::get('/{name}/status', [QueueController::class, 'status']);
});

Route::get('/health', [HealthController::class, 'check']);
```

### Docker do Laravel

Se o Redis estiver rodando no Docker do Laravel:

```yaml
# docker-compose.yml
redis:
  image: redis:alpine
  container_name: lestjam_redis
  restart: unless-stopped
  ports:
    - "6379:6379"
  networks:
    - lestjam_network
```

## 🚀 Uso

### 1. Gerenciar Docker do Laravel

```bash
# Ver status dos containers
./docker_helpers.sh status

# Iniciar serviços
./docker_helpers.sh start

# Testar conexão Redis
./docker_helpers.sh test-connection

# Acessar Redis CLI
./docker_helpers.sh redis-cli
```

### 2. Iniciar o Worker

```bash
# Para Redis no Docker do Laravel
./start_worker_docker.sh

# Para Redis local
./start_worker.sh
```

### 3. Despachando Jobs

```python
from job_dispatcher import JobDispatcher

dispatcher = JobDispatcher()

# Despachar job de email
email_payload = {
    'to': 'usuario@exemplo.com',
    'subject': 'Teste',
    'body': 'Conteúdo do email'
}

result = dispatcher.dispatch_to_laravel('email', email_payload, queue='emails')
print(result)
```

### 4. Processamento Local (Fallback)

```python
# Se Laravel estiver indisponível, processa localmente
local_result = dispatcher.process_locally('data_processing', {
    'operation': 'analysis',
    'data': [1, 2, 3, 4, 5]
})
```

### 5. Verificando Status

```python
# Status de um job
job_status = dispatcher.get_job_status('job_123', source='laravel')

# Status das filas
queue_status = dispatcher.get_queue_status('default')

# Saúde do sistema
health = dispatcher.health_check()
```

## 📁 Estrutura do Projeto

```
├── config.py                  # Configurações do sistema
├── laravel_client.py          # Cliente para comunicação com Laravel
├── job_worker.py              # Worker Celery para processamento
├── job_dispatcher.py          # Despachador principal de jobs
├── example_usage.py           # Exemplos de uso
├── test_system.py             # Script de teste
├── start_worker.sh            # Script para Redis local
├── start_worker_docker.sh     # Script para Redis Docker
├── docker_helpers.sh          # Gerenciador Docker Laravel
├── requirements.txt           # Dependências Python
├── env.example               # Exemplo de variáveis de ambiente
└── README.md                 # Esta documentação
```

## 🔧 Desenvolvimento

### Adicionando Novos Tipos de Jobs

1. **No `job_worker.py`:**
```python
def process_custom_job(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Processa jobs customizados"""
    # Sua lógica aqui
    return {'custom_result': 'success'}
```

2. **No `process_laravel_job`:**
```python
elif job_type == 'custom':
    result = process_custom_job(payload)
```

### Testando

```bash
# Teste básico
python -c "from job_dispatcher import JobDispatcher; print('OK')"

# Teste completo
python test_system.py

# Teste com Docker
./docker_helpers.sh test-connection
```

## 🐳 Docker (Laravel)

Para usar com o Docker do Laravel:

```bash
# 1. Iniciar Laravel + Redis
./docker_helpers.sh start

# 2. Verificar status
./docker_helpers.sh status

# 3. Testar conexão
./docker_helpers.sh test-connection

# 4. Iniciar worker
./start_worker_docker.sh

# 5. Executar exemplo
python example_usage.py
```

## 📊 Monitoramento

O sistema inclui:

- **Health Checks**: Verificação de saúde do Laravel e Celery
- **Status de Jobs**: Rastreamento de jobs individuais
- **Status de Filas**: Monitoramento de filas ativas
- **Logs**: Logs detalhados de todas as operações
- **Docker Integration**: Gerenciamento de containers Laravel

## 🔒 Segurança

- Autenticação via Bearer Token para Laravel
- Validação de dados de entrada
- Timeouts configuráveis para operações
- Fallback seguro para processamento local
- Conexão segura com Redis Docker

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🆘 Suporte

Para suporte, abra uma issue no repositório ou entre em contato com a equipe de desenvolvimento.

---

**Desenvolvido com ❤️ para integração Python-Laravel**
