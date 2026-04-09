# Quick Reference - Common Tasks & Solutions

**Neuro AI 2.0** - Command reference and quickstart for common operations.

## 🚀 Quick Start

### Setup (5 minutes)
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Start API
uvicorn main_api:app --reload
```

### Test It Works
```bash
curl http://localhost:8000/health
# Output: {"status":"ok","version":"2.0.0"}
```

---

## 💬 API Usage - Quick Commands

### Register User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username":"demo",
    "email":"demo@test.com",
    "password":"SecurePass123!"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"demo","password":"SecurePass123!"}'

# Save TOKEN from response
export TOKEN="eyJhbGciOiJIUzI1NiIs..."
```

### Send Chat Message
```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"Hola, ¿cómo estás?"}'
```

### Upload File
```bash
curl -X POST http://localhost:8000/files/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@document.pdf"

# Save FILE_ID from response
export FILE_ID="abc123..."
```

### Read File
```bash
curl http://localhost:8000/files/read/$FILE_ID \
  -H "Authorization: Bearer $TOKEN"
```

### Use File in Chat
```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message":"Resume este documento",
    "file_id":"'$FILE_ID'"
  }'
```

### Generate Image
```bash
curl -X POST http://localhost:8000/images/generate \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Un gato durmiendo en el sol"}'
```

### View Chat History
```bash
curl http://localhost:8000/chat/history \
  -H "Authorization: Bearer $TOKEN"
```

### Clear Chat History
```bash
curl -X DELETE http://localhost:8000/chat/history \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🐍 Python Client - Common Examples

### Initialize
```python
from neuro_ai_client import NeuroAIClient

client = NeuroAIClient("http://localhost:8000")
client.login("demo", "SecurePass123!")
```

### Chat
```python
response = client.chat("Crea una función Python que suma dos números")
print(response['response'])        # AI response
print(response['plan'])            # Detected intents
print(response['execution'])       # Code generated
```

### File Operations
```python
# Upload
result = client.upload_file("document.pdf")
file_id = result['file_id']

# Read
file_info = client.read_file(file_id)
print(file_info.content)

# Use in chat
response = client.chat("Resume esto", file_id=file_id)

# Delete
client.delete_file(file_id)
```

### Images
```python
# Generate
result = client.generate_image("A cosmic cat in space")
print(result['image_path'])

# List
images = client.list_images()
for img in images:
    print(img['filename'], img['prompt'])
```

### History
```python
# Get history
history = client.get_conversation_history()
for msg in history:
    print(f"[{msg.role}] {msg.content}")

# Clear history
client.clear_history()
```

---

## 💻 CLI - Interactive Usage

### Start Interactive Mode
```bash
python neuro_ai_cli.py
```

### CLI Commands Reference
```
register <user> <email>     - Create account
login <user> <password>     - Login
chat <message>              - Send message
file upload <path>          - Upload file
file read <id>              - Read file
file delete <id>            - Delete file
image generate <prompt>     - Generate image
image list                  - List images
history [clear]             - View/clear history
help                        - Show help
exit                        - Exit
```

### Example Session
```
🤖 > register myuser myuser@test.com
🤖 > login myuser mypass
🤖 > chat Hola, ¿puedes ayudarme?
🤖 > file upload document.pdf
🤖 > file read abc123
🤖 > image generate "A beautiful sunset"
🤖 > history
🤖 > exit
```

---

## 🐳 Docker - Common Tasks

### Start All Services
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f api
docker-compose logs -f ollama
```

### Rebuild After Changes
```bash
docker-compose down
docker-compose up -d --build
```

### Access Services
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Ollama: http://localhost:11434
- PostgreSQL: localhost:5432

### Delete Everything (Clean Reset)
```bash
docker-compose down -v
docker-compose up -d
```

---

## 🧪 Testing - Quick Commands

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test
```bash
pytest tests/test_planner.py::test_detect_intents -v
```

### Run with Coverage
```bash
pytest tests/ --cov=app/ --cov-report=html
open htmlcov/index.html
```

### Integration Tests Only
```bash
# API must be running
pytest tests/test_integration.py -v -s
```

---

## ⚙️ Configuration - Quick Reference

### Set Environment Variables

**Windows (PowerShell)**:
```powershell
$env:HUGGINGFACE_API_KEY="hf_xxxxxxxxxxxx"
$env:SECRET_KEY="your-secret-key"
$env:MODEL_NAME="mistral"
```

**Linux/macOS**:
```bash
export HUGGINGFACE_API_KEY="hf_xxxxxxxxxxxx"
export SECRET_KEY="your-secret-key"
export MODEL_NAME="mistral"
```

### Or Create .env File
```bash
cp .env.example .env
nano .env  # Edit with your values
```

### Key Variables
```
SECRET_KEY=your-secret-key-here
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxx
MODEL_NAME=mistral
OLLAMA_HOST=http://localhost:11434
DATABASE_URL=sqlite:///./neuro_ai.db
MAX_FILE_SIZE=50000000
JWT_EXPIRE_MINUTES=60
```

---

## 🔍 Troubleshooting - Quick Solutions

### API Won't Start
```bash
# Check port is free
netstat -ano | findstr :8000

# Use different port
uvicorn main_api:app --port 8001
```

### LLM Error
```bash
# Ensure Ollama running
ollama serve

# In another terminal
ollama pull mistral
```

### Image Generation Fails
```bash
# Set HuggingFace API key
export HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxx
```

### Mobile Can't Connect
```bash
# Get your IP
ipconfig  # Windows
ifconfig  # macOS/Linux

# Update mobile/App.js
const API_URL = "http://YOUR_IP:8000"
```

### Database Error
```bash
# Backup and delete
cp neuro_ai.db neuro_ai.db.backup
rm neuro_ai.db
# Will be recreated on next run
```

---

## 📱 Mobile App - Quick Setup

### Setup
```bash
cd mobile
npm install
npm start
# Scan QR with Expo Go app
```

### Update API URL
Edit `mobile/App.js`:
```javascript
const API_URL = "http://192.168.1.100:8000"  // Your IP
```

### Android Emulator (Special Host)
```javascript
const API_URL = "http://10.0.2.2:8000"
```

---

## 📊 Performance - Typical Times

| Operation | Time |
|-----------|------|
| API Start | <2s |
| Health Check | <100ms |
| Simple Chat | 2-10s |
| Code Generation | 5-20s |
| File Upload | 1-3s |
| File Read (10MB) | 2-5s |
| Image Generation | 30-60s first, 15-30s cached |

---

## 🔐 Security - Key Points

- **Tokens**: Valid for 60 minutes (configurable)
- **Passwords**: Hashed with bcrypt
- **Files**: Isolated per user
- **CORS**: Restrict to specific domains in prod
- **Secrets**: Use environment variables
- **Database**: Use PostgreSQL for production

---

## 📚 Where to Find Docs

| Document | For | Link |
|----------|-----|------|
| QUICKSTART | Getting started | [QUICKSTART.md](QUICKSTART.md) |
| README | Overview | [README.md](README.md) |
| DEPLOYMENT | Production | [DEPLOYMENT.md](DEPLOYMENT.md) |
| TROUBLESHOOTING | Problems | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) |
| CONTRIBUTING | Development | [CONTRIBUTING.md](CONTRIBUTING.md) |
| API Docs | Endpoints | http://localhost:8000/docs |

---

## 🆘 Getting Help

1. **Check docs** - Most answers are here
2. **Search issues** - Your problem likely has a solution
3. **Check logs** - Run with `--log-level debug`
4. **Enable debug** - Set `DEBUG=true`
5. **Create issue** - Provide logs and steps to reproduce

---

## 🎯 Common Use Cases

### Use Case: Code Review Assistant
```bash
# Upload code file
curl -X POST http://localhost:8000/files/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@mycode.py"

# Ask for review
curl -X POST http://localhost:8000/chat/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message":"Revisa este código y sugiere mejoras",
    "file_id":"FILE_ID"
  }'
```

### Use Case: Document Analyzer
```bash
# Upload PDF
python -c "
from neuro_ai_client import NeuroAIClient
client = NeuroAIClient()
client.login('user', 'pass')
file = client.upload_file('report.pdf')
result = client.chat('Summarize this report', file['file_id'])
print(result['response'])
"
```

### Use Case: Batch Processing
```python
import glob
from neuro_ai_client import quick_login

client = quick_login("http://localhost:8000", "user", "pass")

for pdf in glob.glob("*.pdf"):
    result = client.upload_file(pdf)
    content = client.read_file(result['file_id'])
    response = client.chat(f"Summarize: {content.filename}")
    print(f"{pdf}: {response['response'][:100]}...")
```

---

## ✅ Verification Checklist

Before reporting issues:

- [ ] `curl http://localhost:8000/health` returns ok
- [ ] `ollama pull mistral` completes
- [ ] Python venv activated
- [ ] All dependencies installed: `pip list`
- [ ] Test passes: `pytest tests/test_llm.py -v`
- [ ] No firewall blocking 8000, 11434
- [ ] HUGGINGFACE_API_KEY set (for images)
- [ ] No duplicate processes: `netstat -ano | findstr 8000`

---

## 📞 Quick Links

- **GitHub**: [your-repo-url]
- **Issues**: [your-repo-url/issues]
- **Email**: your-email@example.com
- **Documentation**: See markdown files in project root

---

**Happy coding!** 🚀

Last updated: January 2024
