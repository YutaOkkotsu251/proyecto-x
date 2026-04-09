# Neuro AI 2.0 - Complete Documentation Index

**Version**: 2.0.0  
**Status**: Production Ready ✅  
**Last Updated**: 2024

## 📚 Documentation Overview

Comprehensive documentation system for Neuro AI 2.0 intelligent assistant system with advanced capabilities.

---

## 🚀 Quick Navigation

### For New Users
1. **[QUICKSTART.md](QUICKSTART.md)** ⚡ - Get running in 5 minutes
2. **[README.md](README.md)** 📖 - Project overview and features
3. **[demo.py](demo.py)** 🎬 - See features in action

### For Developers
1. **[CONTRIBUTING.md](CONTRIBUTING.md)** 🤝 - How to contribute
2. **[config/environments.py](config/environments.py)** ⚙️ - Configuration guide
3. **[neuro_ai_client.py](neuro_ai_client.py)** 🐍 - Python client library
4. **[neuro_ai_cli.py](neuro_ai_cli.py)** 💻 - Command-line interface

### For System Administrators
1. **[DEPLOYMENT.md](DEPLOYMENT.md)** 🌐 - Deployment guide
2. **[docker-compose.yml](docker-compose.yml)** 🐳 - Docker setup
3. **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** 🔧 - Fix common issues

### API Reference
- **Interactive Docs**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)
- **OpenAPI Spec**: http://localhost:8000/openapi.json

---

## 📋 Project Structure

```
neuro-ai/
│
├── 📁 app/                    # Core application logic
│   ├── agents/                # AI agents (planner, executor, analyst)
│   │   ├── planner.py        # Intent detection with NLU
│   │   ├── executor.py       # Action execution
│   │   └── analyst.py        # Result analysis
│   │
│   ├── core/                  # Core services
│   │   ├── orchestrator.py   # Request orchestration
│   │   └── llm.py            # LLM integration with Ollama
│   │
│   ├── services/              # Business logic
│   │   ├── auth_service.py   # User authentication
│   │   ├── memory_service.py # Conversation history
│   │   ├── file_service.py   # File operations (PDF, DOCX, TXT)
│   │   └── image_service.py  # Image generation (HuggingFace)
│   │
│   ├── models/                # Data models
│   │   ├── user.py           # User model
│   │   └── memory.py         # Chat history model
│   │
│   └── db/
│       └── database.py       # Database configuration
│
├── 📁 api/                    # REST API
│   ├── routes/
│   │   ├── auth.py           # Authentication endpoints
│   │   ├── chat.py           # Chat endpoints
│   │   ├── files.py          # File operations endpoints
│   │   └── images.py         # Image generation endpoints
│   │
│   └── main_api.py           # FastAPI application
│
├── 📁 config/                 # Configuration
│   ├── settings.py           # Main settings
│   └── environments.py       # Environment-specific config
│
├── 📁 tests/                  # Test suite
│   ├── test_planner.py       # Planner tests
│   ├── test_executor.py      # Executor tests
│   ├── test_llm.py           # LLM tests
│   ├── test_api_chat.py      # Chat API tests
│   └── test_integration.py   # Integration tests
│
├── 📁 mobile/                 # React Native app
│   ├── App.js                # Main app
│   └── package.json          # Dependencies
│
├── 📄 main_api.py            # Application entry point
├── 📄 neuro_ai_client.py     # Python client library
├── 📄 neuro_ai_cli.py        # Command-line interface
├── 📄 demo.py                # Feature demonstration
│
├── 🐳 Dockerfile             # Container image
├── 🐳 docker-compose.yml     # Multi-container setup
│
├── 📋 requirements.txt        # Production dependencies
├── 📋 requirements-dev.txt    # Development dependencies
├── 📄 .env.example           # Environment template
│
└── 📚 Documentation/
    ├── README.md             # Project overview
    ├── QUICKSTART.md         # Quick start guide
    ├── DEPLOYMENT.md         # Deployment guide
    ├── TROUBLESHOOTING.md    # Troubleshooting guide
    ├── CONTRIBUTING.md       # Contribution guide
    └── INDEX.md              # This file
```

---

## 🎯 Features Overview

### Core Capabilities

#### 1. Intelligent Chat (Conversational AI)
- **Spanish NLU Support**: Intent detection with spaCy NLP
- **Multi-intent Recognition**: Detects 6+ intents (analizar, generar, buscar, resumir, leer, imagen)
- **Context Awareness**: Maintains conversation history
- **Fallback System**: Regex pattern matching when NLP unavailable

#### 2. Code Generation & Execution
- **Multi-language Support**: Python, Java, JavaScript, C++, Rust, Go
- **Syntax Validation**: AST parsing for Python validation
- **Code Extraction**: Intelligently extracts code from natural language responses
- **Fallback Patterns**: Keyword detection for edge cases

#### 3. File Operations
- **Format Support**: PDF, DOCX, TXT, MD, PY, JSON, LOG
- **PDF Reading**: Full text extraction using pypdf
- **Word Documents**: Content extraction from DOCX with python-docx
- **Text Files**: Direct reading of text-based formats
- **File Isolation**: User-scoped file storage for security
- **Upload Management**: 50MB limit (configurable)

#### 4. Image Generation
- **Text-to-Image**: Stable Diffusion via HuggingFace API
- **Model Selection**: Configurable image generation models
- **Async Processing**: Non-blocking image generation
- **Persistent Storage**: Images saved with metadata

#### 5. Authentication & Security
- **JWT Tokens**: Secure token-based authentication
- **Password Hashing**: bcrypt with salt rounds
- **User Isolation**: Data scoped to authenticated user
- **CORS Protection**: Cross-origin request management

#### 6. Conversation Memory
- **History Storage**: Persistent message history
- **Timestamps**: Track conversation timeline
- **Clear History**: User-requested history deletion
- **Query History**: Retrieve recent conversations

---

## 🏗️ Architecture

### Data Flow

```
User Input (Chat/File)
    ↓
[API Gateway] (FastAPI)
    ↓
[Orchestrator] (Main Pipeline)
    ├─→ [Planner] (Intent Detection)
    ├─→ [Memory Service] (History Retrieval)
    ├─→ [LLM] (Response Generation with Ollama)
    ├─→ [Executor] (Action Execution)
    ├─→ [Analyst] (Result Analysis)
    └─→ [Memory Service] (History Persistence)
    ↓
[API Response]
    ↓
Client (Web/Mobile/CLI)
```

### Component Details

| Component | Purpose | Technology |
|-----------|---------|-----------|
| **API Server** | HTTP REST endpoints | FastAPI 0.115+ |
| **LLM Backend** | Response generation | Ollama (local) |
| **Database** | User/message storage | SQLite (dev), PostgreSQL (prod) |
| **NLU Engine** | Intent detection | spaCy 3.8+ (optional) |
| **Image Gen** | Text-to-image | HuggingFace Stable Diffusion |
| **File Parser** | Document reading | pypdf, python-docx |
| **Mobile App** | User interface | React Native (Expo) |

---

## 📦 Dependencies

### Production
```
fastapi==0.115.0
uvicorn==0.27.0
sqlalchemy==2.0.30
pydantic==2.5.0
python-jose==3.3.0
bcrypt==4.1.3
ollama==0.0.48
pypdf==4.0.0
python-docx==0.8.11
requests==2.31.0
pillow==10.1.0
python-multipart==0.0.22
```

### Development
```
pytest==7.4.3
pytest-mock==3.12.0
pytest-cov==4.1.0
black==23.12.0
ruff==0.1.8
mypy==1.7.1
spacy==3.8.1
```

---

## 🚀 Quick Start Commands

### 1. Setup (First Time)
```bash
# Clone and setup
git clone <repo-url>
cd neuro-ai
python -m venv venv_new
source venv_new/bin/activate  # Windows: venv_new\Scripts\activate
pip install -r requirements.txt
```

### 2. Start Services
```bash
# Terminal 1: Ollama
ollama serve

# Terminal 2: API (in another terminal, venv activated)
uvicorn main_api:app --reload

# Terminal 3: Tests (optional)
pytest tests/ -v
```

### 3. Use API
```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user","email":"user@test.com","password":"pass"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"user","password":"pass"}'
# Copy TOKEN

# Chat
curl -X POST http://localhost:8000/chat/ \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"Hola, saluda"}'
```

---

## 🔌 API Endpoints Reference

### Authentication
```
POST   /auth/register       Create new user
POST   /auth/login          Login and get JWT token
```

### Chat & History
```
POST   /chat/               Send message (with optional file_id)
GET    /chat/history        Get conversation history
DELETE /chat/history        Clear all messages
```

### File Operations
```
POST   /files/upload        Upload file (multipart/form-data)
GET    /files/read/{id}     Read file content
DELETE /files/{id}          Delete file
```

### Image Generation
```
POST   /images/generate     Generate image from prompt
GET    /images/list         List user's images
```

### System
```
GET    /health              API health check
GET    /docs                Interactive documentation (Swagger)
GET    /redoc               Alternative documentation (ReDoc)
```

---

## ⚙️ Configuration Guide

### Environment Variables

```bash
# Security
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=sqlite:///./neuro_ai.db
# Or PostgreSQL: postgresql://user:pass@localhost/neuro_ai_db

# LLM Configuration
MODEL_NAME=mistral
OLLAMA_HOST=http://localhost:11434
LLM_TIMEOUT=120

# Image Generation
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxx
IMAGE_GENERATION_MODEL=stabilityai/stable-diffusion-2-1

# File Upload
MAX_FILE_SIZE=50000000  # 50MB
UPLOAD_DIR=./uploads

# API
JWT_EXPIRE_MINUTES=60
LOG_LEVEL=INFO
```

### Load from .env
```bash
cp .env.example .env
# Edit .env with your values
# Settings load automatically on app start
```

---

## 🧪 Testing

### Run Tests
```bash
# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_planner.py -v

# With coverage
pytest tests/ --cov=app/ --cov-report=html

# Integration tests (requires running API)
pytest tests/test_integration.py -v -s
```

### Test Structure
```
tests/
├── test_planner.py          # Intent detection tests
├── test_executor.py         # Code execution tests
├── test_llm.py              # LLM integration tests
├── test_api_chat.py         # Chat API tests
└── test_integration.py      # Full workflow tests
```

---

## 🐳 Docker Deployment

### Quick Deploy
```bash
docker-compose up -d

# Verify
curl http://localhost:8000/health
```

### Access Services
- **API**: http://localhost:8000
- **Ollama**: http://localhost:11434
- **Database**: localhost:5432 (PostgreSQL)

### Update & Rebuild
```bash
docker-compose down
docker-compose up -d --build
```

---

## 📱 Mobile App

### Setup
```bash
cd mobile
npm install
npm start  # Or: npx expo start
```

### Configuration
Edit `mobile/App.js`:
```javascript
const API_URL = "http://YOUR_IP:8000"
```

### Platforms
- iOS: Scan QR with Camera app
- Android: Scan with Expo Go app
- Web: Open in browser (same machine)

---

## 🐛 Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| API won't start | Check port 8000 not in use: `netstat -ano \| findstr :8000` |
| LLM timeout | Ensure Ollama running: `ollama serve` |
| Image generation fails | Set HUGGINGFACE_API_KEY |
| Mobile can't connect | Use machine IP, not localhost |
| Database locked | Delete `neuro_ai.db` and restart |

See **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** for detailed solutions.

---

## 🤝 Contributing

We welcome contributions! Please see **[CONTRIBUTING.md](CONTRIBUTING.md)** for:
- Development setup
- Code standards
- Testing requirements
- PR process
- Feature requests
- Bug reports

---

## 🔐 Security Considerations

### Implemented
✅ JWT token authentication  
✅ Password hashing with bcrypt  
✅ User data isolation  
✅ CORS protection  
✅ Input validation  
✅ SQL injection protection (ORM)  

### Recommendations for Production
⚠️ Use PostgreSQL (not SQLite)  
⚠️ Enable HTTPS/SSL  
⚠️ Set strong SECRET_KEY  
⚠️ Configure firewall rules  
⚠️ Use environment variables for secrets  
⚠️ Regular backups  
⚠️ Monitor logs  

---

## 📈 Performance Notes

### Typical Response Times
- Simple chat: 2-10s
- Code generation: 5-20s
- File read: 1-5s (depends on file size)
- Image generation: 30-60s first, 15-30s cached
- API latency: <100ms

### Optimization Tips
- Use smaller LLM models for faster responses
- Enable response caching
- Use PostgreSQL for production
- Increase workers for concurrent requests
- Cache generated images

---

## 📞 Support & Resources

### Documentation
- **Quickstart**: [QUICKSTART.md](QUICKSTART.md)
- **Deployment**: [DEPLOYMENT.md](DEPLOYMENT.md)
- **Troubleshooting**: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- **Contributing**: [CONTRIBUTING.md](CONTRIBUTING.md)

### External Resources
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Ollama](https://ollama.ai/)
- [HuggingFace](https://huggingface.co/)
- [React Native](https://reactnative.dev/)

### Getting Help
1. Check documentation
2. Search existing issues
3. Check logs (debug mode)
4. Open GitHub issue with details
5. Contact maintainers

---

## 📊 Project Status

| Component | Status | Last Updated |
|-----------|--------|--------------|
| Core API | ✅ Stable | 2024-01-15 |
| Agents | ✅ Stable | 2024-01-15 |
| File Service | ✅ Stable | 2024-01-15 |
| Image Gen | ✅ Stable | 2024-01-15 |
| Mobile App | ✅ Stable | 2024-01-15 |
| Tests | ✅ 10/10 passing | 2024-01-15 |
| Documentation | ✅ Complete | 2024-01-15 |

---

## 📝 License

[Your License Here]

---

## 🎯 Future Roadmap

### Next Release (2.1)
- [ ] WebSocket real-time chat
- [ ] Web search integration
- [ ] Advanced caching system
- [ ] Analytics dashboard
- [ ] Multi-language UI

### Long Term
- [ ] Distributed LLM support
- [ ] Fine-tuning capability
- [ ] Advanced memory/RAG
- [ ] Cloud deployment templates
- [ ] Mobile app offline support

---

## 📄 Document Manifest

| Document | Purpose | Audience |
|----------|---------|----------|
| README.md | Project overview | Everyone |
| QUICKSTART.md | 5-min setup | New users |
| DEPLOYMENT.md | Production deployment | DevOps/Admins |
| TROUBLESHOOTING.md | Problem solving | All users |
| CONTRIBUTING.md | Development guide | Developers |
| INDEX.md | This document | Navigation |

---

**Version**: 2.0.0  
**Last Updated**: January 2024  
**Status**: Production Ready ✅

For the latest updates, check [README.md](README.md)
