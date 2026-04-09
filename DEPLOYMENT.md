# Guía de Deployment - Neuro AI 2.0

## 📋 Requisitos previos

- Docker & Docker Compose 2.0+ (para deployment en contenedores)
- Python 3.12+ (para deployment local)
- Git
- Cuenta en HuggingFace (para generación de imágenes)

## 🚀 Deployment con Docker Compose (Recomendado)

### 1. Preparar variables de entorno
```bash
# Crear archivo .env
cat > .env << EOF
SECRET_KEY=$(python -c 'import secrets; print(secrets.token_urlsafe(32))')
DATABASE_URL=postgresql://neuro_ai:neuro_ai_password@postgres:5432/neuro_ai_db
MODEL_NAME=mistral
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxx
OLLAMA_HOST=http://ollama:11434
POSTGRES_USER=neuro_ai
POSTGRES_PASSWORD=neuro_ai_password
POSTGRES_DB=neuro_ai_db
EOF
```

### 2. Iniciar servicios
```bash
# Build y start
docker-compose up -d

# Ver logs
docker-compose logs -f api

# Esperar a que Ollama esté listo (30-60 segundos)
docker-compose logs ollama | grep "Listening on"
```

### 3. Descargar modelo LLM en Ollama
```bash
# Entrar al contenedor Ollama
docker exec -it neuro_ai_ollama ollama pull mistral

# O usar otro modelo
# docker exec -it neuro_ai_ollama ollama pull llama2
# docker exec -it neuro_ai_ollama ollama pull neural-chat
```

### 4. Verificar instalación
```bash
# Health check
curl http://localhost:8000/health

# Debería retornar:
# {"status":"ok","version":"2.0.0"}
```

### 5. Detener servicios
```bash
docker-compose down

# Con datos persistentes (base de datos):
docker-compose down -v  # Elimina volúmenes también
```

## 🖥️ Deployment local (sin Docker)

### 1. Preparar environment
```bash
# Crear variables de entorno
# Windows
set SECRET_KEY=your-secret-key-here
set HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxx
set MODEL_NAME=mistral

# macOS/Linux
export SECRET_KEY=your-secret-key-here
export HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxx
export MODEL_NAME=mistral
```

### 2. Instalar dependencies
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download es_core_news_sm
```

### 3. Iniciar Ollama en otra terminal
```bash
ollama serve
# En otra terminal:
ollama pull mistral
```

### 4. Iniciar API
```bash
uvicorn main_api:app --host 0.0.0.0 --port 8000
```

### 5. Verificar
```bash
curl http://localhost:8000/docs
# Abre la API documentation interactiva
```

## 🌐 Deployment en la nube (AWS, Azure, GCP)

### AWS EC2
```bash
# 1. Crear instancia t4g.medium (ARM64) o t3.medium (x86)
# 2. Security Groups: Permitir 8000, 11434

# 3. Conectar SSH
ssh -i "key.pem" ubuntu@your-instance.compute.amazonaws.com

# 4. Instalar Docker
sudo apt-get update
sudo apt-get install -y docker.io docker-compose

# 5. Clonar repo
git clone https://github.com/yourusername/neuro-ai.git
cd neuro-ai

# 6. Configurar .env
nano .env

# 7. Iniciar
docker-compose up -d

# 8. Configurar dominio (Route53 / ElasticIP)
```

### Railway (Más fácil)
```bash
# 1. Conectar a GitHub
# 2. Seleccionar repo
# 3. Variables de entorno: SECRET_KEY, HUGGINGFACE_API_KEY, etc.
# 4. Deploy automático
```

### DigitalOcean App Platform
```bash
# 1. Conectar GitHub
# 2. Crear distrobox.yml en raíz:
version: '3.8'
services:
  api:
    build: .
    http_port: 8000
    envs:
    - SECRET_KEY=${SECRET_KEY}
    - HUGGINGFACE_API_KEY=${HUGGINGFACE_API_KEY}
# 3. Deploy
```

## 🔒 Producción - Checklist de seguridad

- [ ] Cambiar `SECRET_KEY` a una clave aleatoria fuerte
- [ ] Usar `DATABASE_URL` con PostgreSQL (no SQLite)
- [ ] HTTPS/SSL certificado (Let's Encrypt)
- [ ] API Rate limiting (agregar a config)
- [ ] CORS configurado para dominio específico (no "*")
- [ ] JWT expiration (60 minutos recomendado)
- [ ] Logs centralizados
- [ ] Backup automático de base de datos
- [ ] Monitoreo y alertas (Sentry, New Relic)
- [ ] Firewall reglas (solo 8000)

## 📊 Performance & Escalado

### Optimizaciones aplicadas
- Retry logic en LLM (3 intentos)
- Connection pooling SQLAlchemy
- File upload limit (50MB)
- Caché en FileService (opcional)

### Para producción
```python
# En config/settings.py agregar:
WORKER_PROCESSES = 4  # gunicorn workers
MAX_CONNECTIONS = 20
CACHE_ENABLED = True
CACHE_TTL = 300  # 5 minutos
```

### Scaling con Gunicorn
```bash
# Instalar gunicorn
pip install gunicorn

# Correr con múltiples workers
gunicorn main_api:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 🧪 Testing en Producción

```bash
# Health check
curl https://api.yourdomain.com/health

# Registro
curl -X POST https://api.yourdomain.com/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username":"demo",
    "email":"demo@test.com",
    "password":"DemoPass123!"
  }'

# Login
curl -X POST https://api.yourdomain.com/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username":"demo",
    "password":"DemoPass123!"
  }'

# Chat (con TOKEN)
curl -X POST https://api.yourdomain.com/chat/ \
  -H "Authorization: Bearer TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{"message":"Hola, ayúdame con Python"}'
```

## 🚨 Troubleshooting Producción

### API no responde
```bash
# Ver logs
docker-compose logs api

# Reiniciar
docker-compose restart api

# O recrear
docker-compose down
docker-compose up -d
```

### Ollama timeout
```bash
# Aumentar timeout en config
# API_TIMEOUT = 120  # segundos

# O usar un modelo más pequeño
docker exec -it neuro_ai_ollama ollama pull neural-chat
```

### Database errors
```bash
# Verificar conexión PostgreSQL
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d
```

### Memory issues
```bash
# Limitar recursos en docker-compose.yml
services:
  api:
    mem_limit: 2g
    memswap_limit: 2g
```

## 📈 Monitoreo

### Integrar Sentry (error tracking)
```python
# En main_api.py
import sentry_sdk
sentry_sdk.init("https://your-sentry-dsn@sentry.io/xxxx")
```

### Integrar Prometheus (métricas)
```python
from prometheus_client import Counter, Histogram
from fastapi_prometheus_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

## 🔄 CI/CD con GitHub Actions

Crear `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build & Push Docker
        env:
          DOCKER_USERNAME: ${{ secrets.DOCKER_USERNAME }}
          DOCKER_PASSWORD: ${{ secrets.DOCKER_PASSWORD }}
        run: |
          docker build -t $DOCKER_USERNAME/neuro-ai:latest .
          docker login -u $DOCKER_USERNAME -p $DOCKER_PASSWORD
          docker push $DOCKER_USERNAME/neuro-ai:latest
      
      - name: Deploy to Server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SSH_KEY }}
          script: |
            cd /app
            docker-compose pull
            docker-compose up -d
```

## 📞 Soporte & Recursos

- Docs API: `https://api.yourdomain.com/docs`
- GitHub Issues: Reportar bugs
- Email: tu@email.com
