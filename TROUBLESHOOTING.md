# Troubleshooting & Known Issues

## 🟢 Common Issues & Solutions

### API Connection Issues

**Problem: "Connection refused" or "Cannot connect to http://localhost:8000"**

**Solutions:**
1. Check if API is running:
   ```bash
   curl http://localhost:8000/health
   ```

2. Start API if not running:
   ```bash
   uvicorn main_api:app --reload
   # Or on Windows:
   python -m uvicorn main_api:app --reload
   ```

3. Check if port 8000 is in use:
   ```bash
   # Windows:
   netstat -ano | findstr :8000
   
   # macOS/Linux:
   lsof -i :8000
   ```

4. Use different port:
   ```bash
   uvicorn main_api:app --port 8001
   # Update API_URL in mobile app or config
   ```

---

### Ollama/LLM Issues

**Problem: "LLM Error: Connection refused" or "503 Service Unavailable"**

**Symptoms:**
- Chat messages fail with LLM error
- `[Errno 111] Connection refused`
- Timeout waiting for Ollama

**Solutions:**

1. Check if Ollama is running:
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. Start Ollama:
   ```bash
   # Windows: Download from ollama.ai
   # macOS/Linux:
   ollama serve
   ```

3. Pull a model if needed:
   ```bash
   ollama pull mistral    # Default
   ollama pull llama2     # Alternative
   ollama pull neural-chat
   ```

4. Check Ollama connection in config:
   ```python
   # config/settings.py
   OLLAMA_HOST = "http://localhost:11434"  # Verify correct host:port
   ```

5. Increase timeout for slower connections:
   ```bash
   export LLM_TIMEOUT=180  # 3 minutes
   ```

6. Use Remote Ollama:
   ```bash
   export OLLAMA_HOST=http://remote-server:11434
   # Then restart API
   ```

---

### Database Issues

**Problem: "Database is locked" or "disk I/O error"**

**Solutions:**

1. Check database file:
   ```bash
   # Windows
   dir /a neuro_ai.db
   
   # macOS/Linux
   ls -la neuro_ai.db
   ```

2. Delete and recreate if corrupted:
   ```bash
   rm -f neuro_ai.db
   # Database will be recreated on next API start
   ```

3. Switch to PostgreSQL (recommended for production):
   ```bash
   export DATABASE_URL=postgresql://user:pass@localhost/neuro_ai_db
   
   # Install PostgreSQL:
   # macOS: brew install postgresql
   # Windows: Download from postgresql.org
   # Linux: apt-get install postgresql
   ```

---

### Image Generation Issues

**Problem: "403 Forbidden" or "HUGGINGFACE_API_KEY not configured"**

**Solutions:**

1. Get HuggingFace API Key:
   - Go to https://huggingface.co/settings/tokens
   - Create a "Read" token
   - Copy the token

2. Set environment variable:
   ```bash
   # Windows:
   set HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxx
   
   # macOS/Linux:
   export HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxx
   ```

3. Verify key is set:
   ```bash
   # Windows:
   echo %HUGGINGFACE_API_KEY%
   
   # macOS/Linux:
   echo $HUGGINGFACE_API_KEY
   ```

4. Create .env file:
   ```bash
   cp .env.example .env
   # Edit .env and add your API key
   ```

5. Image generation timeout (stuck for 30+ seconds):
   ```bash
   export IMAGE_TIMEOUT=120  # Increase to 2 minutes
   ```

**Problem: "Rate limit exceeded"**
- HuggingFace free tier has limits
- Wait 30 seconds and retry
- Consider paid tier for production

---

### File Upload Issues

**Problem: "File too large" or upload hangs**

**Solutions:**

1. Check file size:
   - Default limit: 50MB
   - Change limit:
     ```bash
     export MAX_FILE_SIZE=104857600  # 100MB
     ```

2. Check disk space:
   ```bash
   # Windows:
   dir C:\
   
   # macOS/Linux:
   df -h
   ```

3. Ensure upload directory exists:
   ```bash
   mkdir -p uploads
   ```

**Problem: "File format not supported"**

**Supported formats:**
- Documents: PDF, DOCX, TXT, MD
- Code: PY, JS, JSON
- Logs: LOG, TXT

**Solutions:**
1. Convert file to supported format
2. Extract text and save as TXT
3. Request new format support (file issue on GitHub)

---

### Authentication Issues

**Problem: "Unauthorized" or "Invalid token"**

**Solutions:**

1. Login again:
   ```bash
   curl -X POST http://localhost:8000/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username":"user","password":"pass"}'
   ```

2. Copy the token and use it:
   ```bash
   curl -H "Authorization: Bearer YOUR_TOKEN_HERE" \
     http://localhost:8000/chat/
   ```

3. Token may have expired (default 60 minutes):
   - Login again to get new token
   - Change expiration in settings:
     ```bash
     export JWT_EXPIRE_MINUTES=1440  # 24 hours
     ```

**Problem: "User already exists"**

**Solutions:**
1. Use different username
2. Login with existing credentials
3. Delete user from database (dev only):
   ```bash
   # Not recommended - use separate test account
   ```

---

### Mobile App Issues

**Problem: "Cannot connect to API from phone"**

**Symptoms:**
- Network request fails
- "Connection refused"
- Works on browser/curl but not mobile

**Solutions:**

1. Find your computer's IP:
   ```bash
   # Windows:
   ipconfig
   # Look for IPv4 Address (e.g., 192.168.1.100)
   
   # macOS/Linux:
   ifconfig | grep inet
   ```

2. Update mobile app config:
   ```javascript
   // mobile/App.js
   const API_URL = "http://192.168.1.100:8000"  // Your IP
   ```

3. Ensure firewall allows port 8000:
   - Windows: Windows Defender Firewall → Allow app through firewall
   - macOS: System Preferences → Security & Privacy → Firewall
   - Linux: `sudo ufw allow 8000`

4. Test connection:
   ```bash
   curl http://192.168.1.100:8000/health
   # Should return: {"status":"ok","version":"2.0.0"}
   ```

5. Use localhost in emulator:
   ```javascript
   // Android Emulator:
   const API_URL = "http://10.0.2.2:8000"  // Special host for emulator
   
   // iOS Simulator:
   const API_URL = "http://127.0.0.1:8000"  // Or use actual IP
   ```

---

### Python Environment Issues

**Problem: "ModuleNotFoundError: No module named 'xxx'"**

**Solutions:**

1. Check virtual environment is activated:
   ```bash
   # Windows:
   venv\Scripts\activate
   
   # macOS/Linux:
   source venv/bin/activate
   ```

2. Install missing package:
   ```bash
   pip install xxx
   ```

3. Reinstall all dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

4. Check Python version:
   ```bash
   python --version
   # Should be 3.11 or higher
   ```

**Problem: "pip: command not found"**

**Solutions:**
```bash
# Use python -m pip instead
python -m pip install -r requirements.txt

# Or install pip
python -m ensurepip --upgrade
```

---

## 🟡 Known Limitations

### Current Software Limitations

1. **SQLite Database**
   - Limited to 1 concurrent writer
   - Not suitable for production with multiple users
   - **Solution:** Use PostgreSQL for production

2. **Ollama LLM Memory**
   - Models loaded in RAM
   - Large models may need 8GB+ RAM
   - No model switching without restart
   - **Solution:** Use smaller models or increase RAM

3. **Image Generation Speed**
   - First generation request slow (model loading)
   - Takes 30-60 seconds typically
   - **Solution:** Cache models, use faster GPUs

4. **File Upload**
   - Limited to 50MB by default
   - No chunked upload for very large files
   - **Solution:** Increase MAX_FILE_SIZE, implement chunks

5. **Spanish NLU**
   - Intent detection may miss complex queries
   - Falls back to regex patterns
   - **Solution:** Provide more training data, use more advanced NLP

---

### Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Simple Chat | 2-10s | Depends on LLM size |
| Code Generation | 5-20s | Mistral: ~10s |
| File Upload (10MB) | 1-3s | Network dependent |
| File Read (PDF 100MB) | 2-5s | Depends on file size |
| Image Generation | 30-60s | First run loads model |
| Image Generation (cached) | 15-30s | Subsequent runs |

---

## 🔧 Debug Mode

### Enable Debug Logging

```python
# config/settings.py
import logging
logging.basicConfig(level=logging.DEBUG)

# Or via environment
export LOG_LEVEL=DEBUG
```

### Run with Verbose Output

```bash
uvicorn main_api:app --reload --log-level debug
```

### Check Logs

```bash
# See last 50 lines
tail -50 logs/app.log

# Watch logs in real-time
tail -f logs/app.log
```

---

## 🧪 Testing & Validation

### Run Full Test Suite

```bash
pytest tests/ -v
```

### Run Integration Tests

```bash
# Requires API running
pytest tests/test_integration.py -v -s
```

### Test Specific Feature

```bash
pytest tests/test_planner.py::TestPlannerAgent::test_detect_intents -v
```

---

## 📞 Getting Help

1. **Check this document** - Most common issues are listed here
2. **Check API logs** - Look for error messages
3. **Run health checks** - Use `/health` endpoint
4. **Enable debug mode** - Get more detailed logs
5. **Open GitHub issue** - Provide logs and reproduction steps
6. **Email support** - For urgent issues

---

## 🐛 Reporting Bugs

**Include when reporting:**
- OS and Python version
- Steps to reproduce
- Error message (full traceback)
- API logs (use debug mode)
- Output of:
  ```bash
  python --version
  pip list
  curl http://localhost:8000/health
  ```

---

## ✅ Verification Checklist

Before reporting issue, verify:

- [ ] API is running: `curl http://localhost:8000/health`
- [ ] Python venv is activated
- [ ] All dependencies installed: `pip list | grep -i neuro`
- [ ] Ollama is running: `curl http://localhost:11434/api/tags`
- [ ] Database file exists: `ls -la neuro_ai.db` (or check SQLite)
- [ ] No port conflicts: `netstat -ano | findstr :8000` (Windows)
- [ ] Environment variables set: `echo $HUGGINGFACE_API_KEY`
- [ ] Firewall allows ports 8000, 11434
- [ ] Latest dependencies: `pip install -r requirements.txt --upgrade`

---

## 🔄 Regular Maintenance

### Weekly
- [ ] Check API logs for errors
- [ ] Update dependencies: `pip install -r requirements.txt --upgrade`

### Monthly
- [ ] Backup database: `cp neuro_ai.db neuro_ai.db.backup`
- [ ] Clear old uploads: Find files older than 30 days
- [ ] Review and clear history: `DELETE FROM messages WHERE created_at < DATE('now','-30 days');`

### Quarterly
- [ ] Test disaster recovery
- [ ] Update system packages
- [ ] Rotate security keys
- [ ] Review and update documentation
