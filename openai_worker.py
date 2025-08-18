#!/usr/bin/env python3
"""
Python Worker for OpenAI Requests via Redis
This worker listens to Redis queue and processes messages with OpenAI API
Integrated with our Laravel-Python job system
"""

import redis
import json
import time
import openai
import os
from typing import Dict, Any
import logging
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class OpenAIWorker:
    def __init__(self):
        # Redis connection using our config
        self.redis_client = redis.Redis(
            host=Config.REDIS_HOST,
            port=Config.REDIS_PORT,
            db=Config.REDIS_DB,
            password=Config.REDIS_PASSWORD,
            decode_responses=True,
            socket_connect_timeout=5
        )
        
        # OpenAI configuration
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
            
        self.openai_client = openai.OpenAI(api_key=api_key)
        
        # Queue names
        self.request_queue = 'lestjam_database_openai_requests'  # Fila correta do Laravel
        self.response_queue = 'lestjam_database_openai_responses'  # Nova fila para respostas
        self.response_prefix = 'openai_response:'
        self.status_prefix = 'openai_status:'
        
        logger.info("OpenAI Worker initialized")
        logger.info(f"Redis: {Config.REDIS_HOST}:{Config.REDIS_PORT}")
        logger.info(f"Queue: {self.request_queue}")
    
    def process_message(self, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process message with OpenAI API"""
        try:
            logger.info(f"🔍 Analisando dados da mensagem...")
            logger.info(f"📋 Mensagem completa: {json.dumps(message_data, indent=2)}")
            
            user_message = message_data.get('message', '')
            model = message_data.get('model', 'gpt-3.5-turbo')
            max_tokens = message_data.get('max_tokens', 150)
            temperature = message_data.get('temperature', 0.7)
            system_prompt = message_data.get('system_prompt', 'You are a helpful assistant in a chat application.')
            chat_id = message_data.get('chat_id')  # Extrair chat_id
            user_id = message_data.get('user_id')  # Extrair user_id também
            
            logger.info(f"📝 Parâmetros extraídos:")
            logger.info(f"   💬 Mensagem: {user_message}")
            logger.info(f"   🤖 Modelo: {model}")
            logger.info(f"   🔢 Max tokens: {max_tokens}")
            logger.info(f"   🌡️ Temperatura: {temperature}")
            logger.info(f"   ⚙️ System prompt: {system_prompt}")
            logger.info(f"   💭 Chat ID: {chat_id}")
            logger.info(f"   👤 User ID: {user_id}")
            
            logger.info(f"🚀 Chamando API OpenAI...")
            
            # Call OpenAI API
            response = self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            logger.info(f"✅ Resposta da OpenAI recebida!")
            logger.info(f"📊 Uso de tokens: {response.usage}")
            logger.info(f"🏁 Finish reason: {response.choices[0].finish_reason}")
            
            ai_response = response.choices[0].message.content
            
            result = {
                'response': ai_response,
                'model': model,
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                'finish_reason': response.choices[0].finish_reason,
                'chat_id': chat_id,  # Incluir chat_id no resultado
                'user_id': user_id    # Incluir user_id no resultado
            }
            
            logger.info(f"📤 Resposta gerada: {ai_response[:100]}...")
            return result
            
        except Exception as e:
            logger.error(f"💥 Erro ao processar mensagem com OpenAI: {e}")
            logger.error(f"📋 Traceback completo:", exc_info=True)
            return {
                'error': str(e),
                'status': 'failed'
            }
    
    def update_status(self, request_id: str, status: str, details: str = None, chat_id: str = None, user_id: str = None):
        """Update request status in Redis"""
        status_data = {
            'id': request_id,
            'status': status,
            'timestamp': time.time(),
            'details': details
        }
        
        # Incluir chat_id e user_id se disponíveis
        if chat_id is not None:
            status_data['chat_id'] = chat_id
        if user_id is not None:
            status_data['user_id'] = user_id
        
        status_key = f"{self.status_prefix}{request_id}"
        self.redis_client.setex(status_key, 300, json.dumps(status_data))  # Expire in 5 minutes
        
        logger.info(f"Status updated: {request_id} -> {status}")
    
    def send_response(self, request_id: str, response_data: Dict[str, Any]):
        """Send response back to Redis"""
        response_data['id'] = request_id
        response_data['timestamp'] = time.time()
        response_data['status'] = 'completed'
        
        # Salvar resposta com TTL (5 minutos)
        response_key = f"{self.response_prefix}{request_id}"
        self.redis_client.setex(response_key, 300, json.dumps(response_data))
        
        # PUBLICAR NA FILA DE RESPOSTA para o Laravel escutar
        response_for_laravel = {
            'id': request_id,
            'chat_id': response_data.get('chat_id'),  # Incluir chat_id
            'user_id': response_data.get('user_id'),  # Incluir user_id
            'response': response_data.get('response', ''),
            'model': response_data.get('model', ''),
            'usage': response_data.get('usage', {}),
            'timestamp': time.time(),
            'status': 'completed',
            'source': 'python_worker'
        }
        
        # Adicionar à fila de resposta (Laravel escuta aqui)
        self.redis_client.lpush(self.response_queue, json.dumps(response_for_laravel))
        
        logger.info(f"Response sent to Redis: {response_key}")
        logger.info(f"Response published to queue: {self.response_queue}")
        logger.info(f"Laravel can now listen to: {self.response_queue}")
    
    def get_request_status(self, request_id: str) -> Dict[str, Any]:
        """Get current status of a request"""
        status_key = f"{self.status_prefix}{request_id}"
        response_key = f"{self.response_prefix}{request_id}"
        
        status_data = self.redis_client.get(status_key)
        response_data = self.redis_client.get(response_key)
        
        result = {'id': request_id}
        
        if status_data:
            result.update(json.loads(status_data))
        
        if response_data:
            result['response'] = json.loads(response_data)
        
        return result
    
    def run(self):
        """Main worker loop"""
        logger.info(f"Starting OpenAI worker, listening to queue: {self.request_queue}")
        
        while True:
            try:
                # Wait for message from Redis queue
                logger.info("🔄 Aguardando mensagem da fila Redis...")
                message = self.redis_client.brpop(self.request_queue, timeout=1)
                
                if message:
                    queue_name, message_data = message
                    logger.info(f"📨 Mensagem recebida da fila: {queue_name}")
                    logger.info(f"📄 Dados brutos: {message_data}")
                    
                    try:
                        data = json.loads(message_data)
                        logger.info(f"✅ JSON parseado com sucesso: {json.dumps(data, indent=2)}")
                    except json.JSONDecodeError as e:
                        logger.error(f"❌ Erro ao fazer parse do JSON: {e}")
                        logger.error(f"📄 Dados que falharam: {message_data}")
                        continue
                    
                    request_id = data.get('id', f"req_{int(time.time())}")
                    chat_id = data.get('chat_id')  # Extrair chat_id para usar no status
                    user_id = data.get('user_id')  # Extrair user_id para usar no status
                    logger.info(f"🆔 Processando requisição OpenAI: {request_id}")
                    
                    # Update status to processing
                    self.update_status(request_id, 'processing', 'Request received and being processed', chat_id, user_id)
                    
                    # Process the message
                    logger.info(f"🚀 Iniciando processamento da mensagem...")
                    result = self.process_message(data)
                    logger.info(f"📤 Resultado do processamento: {json.dumps(result, indent=2)}")
                    
                    if 'error' in result:
                        # Update status to failed
                        logger.error(f"❌ Falha no processamento: {result['error']}")
                        self.update_status(request_id, 'failed', result['error'], chat_id, user_id)
                    else:
                        # Update status to completed
                        logger.info(f"✅ Processamento concluído com sucesso")
                        self.update_status(request_id, 'completed', 'Request processed successfully', chat_id, user_id)
                        
                        # Enviar resposta usando ambos os métodos
                        self.send_response(request_id, result)  # Fila de resposta
                        self.publish_response(request_id, result)  # Pub/Sub
                        
                        logger.info(f"🎉 Resposta enviada por ambos os métodos!")
                        logger.info(f"   📤 Fila: {self.response_queue}")
                        logger.info(f"   📡 Canal: openai_response_channel")
                    
                else:
                    # No message, continue loop
                    logger.debug("⏳ Nenhuma mensagem na fila, continuando...")
                    time.sleep(0.1)
                    
            except KeyboardInterrupt:
                logger.info("🛑 OpenAI Worker stopped by user")
                break
            except Exception as e:
                logger.error(f"💥 Erro inesperado no worker loop: {e}")
                logger.error(f"📋 Traceback completo:", exc_info=True)
                time.sleep(1)

    def publish_response(self, request_id: str, response_data: Dict[str, Any]):
        """Publish response using Redis pub/sub (alternative method)"""
        channel = f"openai_response_channel"
        
        message = {
            'type': 'openai_response',
            'request_id': request_id,
            'chat_id': response_data.get('chat_id'),  # Incluir chat_id
            'user_id': response_data.get('user_id'),  # Incluir user_id
            'response': response_data.get('response', ''),
            'model': response_data.get('model', ''),
            'usage': response_data.get('usage', {}),
            'timestamp': time.time(),
            'status': 'completed'
        }
        
        # Publicar no canal (Laravel pode se inscrever aqui)
        self.redis_client.publish(channel, json.dumps(message))
        
        logger.info(f"Response published to channel: {channel}")
        logger.info(f"Laravel can subscribe to: {channel}")
        
        return channel

def create_openai_request(message: str, model: str = 'gpt-3.5-turbo', 
                         max_tokens: int = 150, temperature: float = 0.7,
                         system_prompt: str = None, chat_id: str = None, user_id: str = None) -> str:
    """
    Helper function to create an OpenAI request in Redis
    Returns the request ID
    """
    import redis
    from config import Config
    
    redis_client = redis.Redis(
        host=Config.REDIS_HOST,
        port=Config.REDIS_PORT,
        db=Config.REDIS_DB,
        password=Config.REDIS_PASSWORD,
        decode_responses=True
    )
    
    request_id = f"openai_{int(time.time())}_{hash(message) % 10000}"
    
    request_data = {
        'id': request_id,
        'message': message,
        'model': model,
        'max_tokens': max_tokens,
        'temperature': temperature,
        'timestamp': time.time()
    }
    
    # Incluir chat_id e user_id se fornecidos
    if chat_id is not None:
        request_data['chat_id'] = chat_id
    if user_id is not None:
        request_data['user_id'] = user_id
    
    if system_prompt:
        request_data['system_prompt'] = system_prompt
    
    logger.info(f"📤 Criando requisição OpenAI no Redis:")
    logger.info(f"   🆔 ID: {request_id}")
    logger.info(f"   📝 Dados: {json.dumps(request_data, indent=2)}")
    logger.info(f"   🗄️ Fila: lestjam_database_openai_requests")
    
    # Add to queue
    result = redis_client.lpush('lestjam_database_openai_requests', json.dumps(request_data))
    logger.info(f"   ✅ Adicionado à fila Redis (posição: {result})")
    
    logger.info(f"OpenAI request created: {request_id}")
    return request_id

if __name__ == "__main__":
    try:
        worker = OpenAIWorker()
        worker.run()
    except Exception as e:
        logger.error(f"Failed to start OpenAI worker: {e}")
        exit(1)
