# Guía rápida de inicio - Neuro AI 2.0

## ⚡ Inicio rápido en 5 minutos

### 1. Clonar y preparar
```bash
cd c:\Users\ez636\OneDrive\Desktop\IA\IA
python -m venv venv_new
venv_new\Scripts\activate  # Windows
# source venv_new/bin/activate  # macOS/Linux
```

### 2. Instalar todo
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python -m spacy download es_core_news_sm 2>/dev/null || echo "spacy optional"
```

### 3. Verificar instalación
```bash
python -m pytest -q
# Debería mostrar: 10 passed
```

### 4. Correr API
```bash
uvicorn main_api:app --reload
# La API estará en: http://localhost:8000
# Documentación interactiva: http://localhost:8000/docs
```

### 5. Probar con curl
```bash
# Crear usuario
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@test.com","password":"pass123"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"pass123"}'

# Copiar el "token" de la respuesta y usarlo en:

# Chat
curl -X POST http://localhost:8000/chat/ \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"message":"Crea una función Python para sumar dos números"}'
```

## 📱 Mobile (React Native)

```bash
cd mobile
npm install
npx expo start
# Scanea el QR con tu teléfono o emulador
# Cambia API_URL a tu IP local primero
```

## 🎨 Generar imágenes

Requiere API key de HuggingFace:

1. Ir a https://huggingface.co/settings/tokens
2. Crear un token de lectura
3. Exportar: `export HUGGINGFACE_API_KEY=hf_xxx`
4.Usar endpoint:

```bash
curl -X POST http://localhost:8000/images/generate \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Un gato cósmico en el espacio"}'
```

## 📄 Lectura de archivos

### Subir
```bash
curl -X POST http://localhost:8000/files/upload \
  -H "Authorization: Bearer <TOKEN>" \
  -F "file=@documento.pdf"
```

Retorna: `file_id`

### Leer
```bash
curl http://localhost:8000/files/read/FILE_ID \
  -H "Authorization: Bearer <TOKEN>"
```

### Usar en chat
```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"message":"Resume este documento","file_id":"FILE_ID"}'
```

## 🧠 Agentes (sin API)

```python
from app.agents.planner import PlannerAgent
from app.agents.executor import ExecutorAgent

planner = PlannerAgent()
executor = ExecutorAgent()

user_input = "Crea una clase Python para personas"
plan = planner.run(user_input)  # Detecta intención

llm_response = """
```python
class Persona:
    def __init__(self, nombre, edad):
        self.nombre = nombre
        self.edad = edad
```
"""

result = executor.run(plan, llm_response)
print(result['action'])  # 'code_generated'
print(result['code'])    # El código extraído
```

## 🔍 Troubleshooting

### "ModuleNotFoundError: No module named 'ollama'"
- pip install ollama

### "HUGGINGFACE_API_KEY not configured"
- Necesario para generar imágenes
- Ir a https://huggingface.co/settings/tokens
- Crear token y exportar como variable

### "No module named 'spacy'"
- Opcional pero mejora detección de intenciones
- python -m pip install spacy
- python -m spacy download es_core_news_sm

### Puertos ocupados
- Cambiar puerto: `uvicorn main_api:app --port 8001`
- API_URL en mobile: `http://localhost:8001`

## 📚 Más info

- Documentación completa: Ver README.md
- Tests: pytest tests/
- Demo de features: python demo.py
- API docs interactiva: http://localhost:8000/docs

## 🚀 Siguiente paso

1. Cambiar DATABASE_URL a PostgreSQL para producción
2. Agregar more_agents (búsqueda web, enviar emails, etc)
3. WebSocket para chat en tiempo real
4. Caché de respuestas
5. Rate limiting por usuario
