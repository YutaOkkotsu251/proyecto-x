# Neuro AI 2.0 - IA con lectura de archivos, generación de imágenes y código

Sistema de asistente IA avanzado con capacidad de leer PDFs, DOCX, TXT, generar imágenes y crear código sin restricciones.

## ✨ Características principales

- **Chat inteligente**: Conversaciones con historial y memoria
- **Lectura de archivos**: Soporte para PDF, DOCX, TXT, JSON, MD, PY
- **Generación de imágenes**: Crea imágenes a partir de prompts (Stable Diffusion)
- **Generación de código**: Crea código en cualquier lenguaje sin restricciones
- **Análisis de código**: Lee y analiza archivos de programación
- **Detección de intenciones**: NLU con spaCy o fallback regex
- **API segura**: JWT + Bearer token
- **Base de datos**: SQLite/PostgreSQL con memoria persistente

## 🚀 Instalación

### 1. Crear virtualenv
```bash
python -m venv venv_new
source venv_new/bin/activate  # Windows: venv_new\Scripts\activate
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python -m spacy download es_core_news_sm  # Opcional pero recomendado
```

### 3. Variables de entorno
```bash
# Crear .env o exportar:
export MODEL_NAME="llama3"
export HUGGINGFACE_API_KEY="tu_token_aqui"
export SECRET_KEY="tu_clave_secreta"
export DATABASE_URL="sqlite:///./neuro.db"
export UPLOAD_DIR="./uploads"
export MAX_FILE_SIZE="50000000"  # 50MB
```

### 4. Correr la API
```bash
uvicorn main_api:app --reload --host 0.0.0.0 --port 8000
```

## 📱 App móvil

### Configurar URL
En `mobile/App.js`:
```javascript
const API_URL = "http://192.168.x.y:8000";  // Tu IP local
```

### Correr
```bash
cd mobile
npm install
npx expo start
# o
npx react-native run-android
npx react-native run-ios
```

## 📚 Endpoints API

### Autenticación
- `POST /auth/register` - Crear usuario
- `POST /auth/login` - Iniciar sesión (retorna JWT)

### Chat
- `POST /chat/` - Enviar mensaje (soporta file_id)
- `GET /chat/history` - Ver historial
- `DELETE /chat/history` - Borrar historial

### Archivos
- `POST /files/upload` - Subir archivo
- `GET /files/read/{file_id}` - Leer archivo
- `DELETE /files/{file_id}` - Eliminar archivo

Formatos soportados:
- PDF (`.pdf`)
- Word (`.docx`)
- Texto (`.txt`, `.md`, `.py`, `.json`, `.log`)

### Imágenes
- `POST /images/generate` - Generar imagen desde prompt
- `GET /images/list` - Listar imágenes del usuario

## 🧪 Tests

```bash
pytest -q
pytest -v  # verbose
pytest tests/test_planner.py  # test específico
```

## 🎯 Ejemplos de uso

### Chat simple
```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"message": "Crea una función Python que calcule primos"}'
```

### Subir y leer archivo
```bash
# Upload
curl -X POST http://localhost:8000/files/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@documento.pdf"

# Read
curl http://localhost:8000/files/read/file_id \
  -H "Authorization: Bearer <token>"
```

### Generar imagen
```bash
curl -X POST http://localhost:8000/images/generate \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Un robot futurista en una ciudad cyberpunk"}'
```

## 🏗️ Arquitectura

```
api/
├── routes/
│   ├── auth.py        # Login/Register
│   ├── chat.py        # Chat principal
│   ├── files.py       # Upload/Read de archivos
│   └── images.py      # Generación de imágenes

app/
├── agents/
│   ├── planner.py     # Detecta intenciones (NLU)
│   ├── executor.py    # Ejecuta acciones
│   └── analyst.py     # Analiza resultados
├── core/
│   ├── llm.py         # Llamadas a Ollama/LLM
│   └── orchestrator.py # Pipeline principal
├── services/
│   ├── auth_service.py       # JWT + hashing
│   ├── memory_service.py     # Persistencia de historial
│   ├── file_service.py       # Lectura de archivos
│   └── image_service.py      # Generación de imágenes
├── models/
│   ├── user.py
│   └── memory.py
└── db/
    └── database.py

tests/
├── test_planner.py
├── test_executor.py
├── test_llm.py
└── test_api_chat.py

mobile/
└── App.js  # React Native UI

config/
└── settings.py
```

## 🔧 Modelos soportados

### LLM
- `llama3` (default, local con Ollama)
- Cualquier modelo soportado por Ollama

### Imágenes
- `stabilityai/stable-diffusion-2-1` (default)
- `stabilityai/stable-diffusion-3-large`
- Otros modelos de Hugging Face

## ⚡ Performance

- Lectura de archivos: <1s para PDFs <10MB
- Generación de imágenes: 15-30s (depende del modelo)
- Respuestas LLM: Depende del modelo local

## 📝 Logs

Logs en consola en formato: `[TIMESTAMP] [LEVEL] message`

Para producción, agregar:
```python
import logging
handler = logging.FileHandler("app.log")
```

## 🔐 Seguridad

- Passwords hasheadas con bcrypt
- JWT con expiración configurable (default 24h)
- CORS habilitado (permitir todas las origins en dev)
- Validación de tamaños de archivo
- Sanitización de inputs

## ⚠️ Limitaciones actuales

- Max file size: 50MB (configurable)
- Respuestas de LLM: Sin streaming (puede agregarse)
- Generación de imágenes: Requiere API key de HuggingFace
- Base de datos: SQLite por default (cambiar a PostgreSQL para producción)

## 🚢 Deployment

### Docker
```dockerfile
FROM python:3.14
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://user:pass@db:5432/neuroai
      HUGGINGFACE_API_KEY: ${HUGGINGFACE_API_KEY}
  db:
    image: postgres:15
    environment:
      POSTGRES_PASSWORD: password
```

## 📞 Soporte y contribuciones

Para issues, feature requests o contribuciones, por favor abre un issue o PR.

## 📄 Licencia

MIT
