# Contributing Guide - Neuro AI

Thank you for interest in contributing to Neuro AI! This document provides guidelines and instructions for contributing.

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Git
- Docker (optional, for containerized development)
- Virtual environment (venv/conda)

### Development Setup

```bash
# Clone repository
git clone https://github.com/yourusername/neuro-ai.git
cd neuro-ai

# Create virtual environment
python -m venv venv_dev
source venv_dev/bin/activate  # Windows: venv_dev\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Setup pre-commit hooks
pre-commit install

# Verify setup
pytest tests/ -v
```

## 📋 Development Workflow

### 1. Create Feature Branch

```bash
# Create branch with descriptive name
git checkout -b feature/your-feature-name
# or for bugfixes:
git checkout -b fix/issue-description
```

### 2. Make Changes

- **Code Style**: Follow PEP 8
- **Type Hints**: Add type hints to new code
- **Docstrings**: Add Google-style docstrings
- **Tests**: Write tests for new features

### 3. Run Quality Checks

```bash
# Format code
black .
ruff check . --fix

# Type checking
mypy app/

# Run tests
pytest tests/ -v --cov=app/

# Lint
pre-commit run --all-files
```

### 4. Commit Changes

```bash
# Commit with descriptive message
git commit -m "feat: add image generation support"

# Use conventional commits:
# - feat: New feature
# - fix: Bug fix
# - docs: Documentation changes
# - test: Test additions/changes
# - refactor: Code refactoring
# - perf: Performance improvements
# - chore: Build/dependency changes
```

### 5. Push and Create PR

```bash
# Push to your fork
git push origin feature/your-feature-name

# Create Pull Request on GitHub
# Include:
# - Description of changes
# - Related issue(s)
# - Screenshots/examples if applicable
```

## 🏗️ Project Structure

```
neuro-ai/
├── app/
│   ├── agents/           # Planning, execution, analysis
│   │   ├── planner.py
│   │   ├── executor.py
│   │   └── analyst.py
│   ├── core/            # Orchestration and LLM
│   │   ├── orchestrator.py
│   │   └── llm.py
│   ├── db/              # Database models
│   │   └── database.py
│   ├── models/          # Data models
│   │   ├── user.py
│   │   └── memory.py
│   └── services/        # Business logic
│       ├── auth_service.py
│       ├── memory_service.py
│       ├── file_service.py
│       └── image_service.py
├── api/
│   ├── routes/          # API endpoints
│   │   ├── auth.py
│   │   ├── chat.py
│   │   ├── files.py
│   │   └── images.py
│   └── main_api.py      # FastAPI app
├── config/              # Configuration
│   ├── settings.py
│   └── environments.py
├── tests/               # Unit/integration tests
│   ├── test_planner.py
│   ├── test_executor.py
│   ├── test_llm.py
│   └── test_integration.py
├── mobile/              # React Native app
│   ├── App.js
│   └── package.json
├── main_api.py          # Entry point
└── neuro_ai_client.py   # Python client library
```

## ✨ Adding New Features

### Example: Add Web Search Intent

#### 1. Update Planner

```python
# app/agents/planner.py

def _detect_intents_regex(self, text: str) -> List[str]:
    """Detect intents using regex patterns"""
    intents = []
    
    text_lower = text.lower()
    
    # Add new search pattern
    if any(word in text_lower for word in ['buscar', 'search', 'find']):
        intents.append("buscar")
    
    # ... rest of patterns
    intents.append("responder")  # Always include
    return intents
```

#### 2. Update Executor

```python
# app/agents/executor.py

def run(self, plan: List[str], response: str) -> Dict[str, Any]:
    """Execute actions based on plan"""
    
    result = {
        "action": None,
        "output": None,
        "error": None,
        "code": None
    }
    
    for action in plan:
        if action == "buscar":
            return self._handle_search(response)
        # ... other actions
    
    return result

def _handle_search(self, response: str) -> Dict[str, Any]:
    """Handle search action"""
    # Extract search terms from response
    # Call web search API
    # Return results
    pass
```

#### 3. Add Tests

```python
# tests/test_executor.py

def test_search_action():
    """Test search action execution"""
    executor = ExecutorAgent()
    plan = ["buscar"]
    response = "Buscar información sobre Python"
    
    result = executor.run(plan, response)
    
    assert result["action"] == "buscar"
    assert "results" in result["output"]
```

#### 4. Add API Endpoint (Optional)

```python
# api/routes/search.py

from fastapi import APIRouter, Depends, HTTPException

router = APIRouter(prefix="/api/search", tags=["search"])

@router.post("/")
async def search(
    query: str,
    token: str = Depends(oauth2_scheme)
) -> Dict:
    """Search endpoint"""
    # Validate token
    # Perform search
    # Return results
    return {"results": [...]}
```

#### 5. Update Documentation

- Add feature to README.md
- Add usage example to demo.py
- Document in API docs (FastAPI auto-generates)

### Example: Add New Language Support

#### 1. Add Language Files

```
app/
├── locales/
│   ├── en.json
│   ├── es.json
│   └── fr.json
```

#### 2. Create Language Service

```python
# app/services/language_service.py

import json
from pathlib import Path

class LanguageService:
    def __init__(self, language: str = "en"):
        self.language = language
        self.strings = self._load_strings()
    
    def _load_strings(self) -> dict:
        path = Path(f"app/locales/{self.language}.json")
        with open(path) as f:
            return json.load(f)
    
    def get(self, key: str) -> str:
        return self.strings.get(key, f"Missing: {key}")
```

## 🧪 Testing Guidelines

### Unit Tests

```python
# tests/test_planner.py
import pytest
from app.agents.planner import PlannerAgent

@pytest.fixture
def planner():
    return PlannerAgent()

def test_detect_intents(planner):
    """Test intent detection"""
    result = planner.run("Crea una función Python")
    assert "generar" in result

def test_fallback_intent(planner):
    """Test responder fallback"""
    result = planner.run("xyz random text")
    assert "responder" in result
```

### Integration Tests

```python
# tests/test_integration.py
def test_chat_workflow(client):
    """Test complete chat workflow"""
    response = client.chat("Create a function")
    
    assert "response" in response
    assert "plan" in response
    assert isinstance(response["plan"], list)
```

### Test Coverage

```bash
# Generate coverage report
pytest --cov=app/ --cov-report=html

# View report
open htmlcov/index.html
```

## 📚 Code Standards

### Style Guide

```python
# ✅ Good
def calculate_total(items: List[float]) -> float:
    """
    Calculate total of items.
    
    Args:
        items: List of numbers
        
    Returns:
        Sum of all items
    """
    return sum(items)

# ❌ Bad
def calc_total(items):
    return sum(items)
```

### Type Hints

```python
# ✅ Good
from typing import List, Dict, Optional

def process_data(
    data: Dict[str, Any],
    filter_key: Optional[str] = None
) -> List[str]:
    """Process data with optional filter."""
    pass

# ❌ Bad
def process_data(data, filter_key=None):
    pass
```

### Docstrings

```python
# ✅ Google Style
def authenticate(username: str, password: str) -> Optional[str]:
    """
    Authenticate user and return JWT token.
    
    Args:
        username: User's username
        password: User's password (will be hashed)
        
    Returns:
        JWT token string if successful, None otherwise
        
    Raises:
        ValueError: If username or password is empty
        
    Example:
        >>> token = authenticate("john", "secret")
        >>> print(token)
        "eyJhbGciOiJIUzI1NiIs..."
    """
    pass
```

## 🚨 Common Mistakes to Avoid

1. **Not testing changes**
   - Always run `pytest tests/` before submitting
   
2. **Hardcoded values**
   - Use environment variables in `config/`
   
3. **Missing error handling**
   - Catch exceptions and provide meaningful errors
   
4. **Blocking operations**
   - Use async/await for I/O operations in FastAPI
   
5. **Not validating input**
   - Always validate user input and API parameters
   
6. **Adding dependencies without discussion**
   - Discuss large new dependencies in PR/issue first

## 🔄 Review Process

### What We Look For

- **Functionality** - Does it work as intended?
- **Tests** - Are there adequate tests?
- **Documentation** - Is it documented?
- **Code Quality** - Does it follow standards?
- **Performance** - Does it impact performance?
- **Security** - Are there security concerns?

### Feedback Loop

1. Submit PR
2. Automated checks run (tests, linting, coverage)
3. Maintainers review and request changes
4. You update code based on feedback
5. PR is merged when approved

## 🐛 Reporting Bugs

### Bug Report Template

```markdown
**Description**
Brief description of the bug.

**Steps to Reproduce**
1. Step 1
2. Step 2
3. Step 3

**Expected Behavior**
What should happen.

**Actual Behavior**
What actually happens.

**Error Message**
```
Full error traceback
```

**Environment**
- OS: Windows/macOS/Linux
- Python: 3.11.x
- Neuro AI version: 2.0.0

**Screenshots**
If applicable, add screenshots.
```

## 💡 Feature Requests

```markdown
**Title**: Clear, descriptive title

**Description**
Detailed description of proposed feature.

**Motivation**
Why would this feature be useful?

**Proposed Solution**
How should it work?

**Alternative Solutions**
Any other approaches?

**Additional Context**
Screenshots, examples, related issues.
```

## 📖 Documentation

### Where to Document

- **README.md** - Overview and quick start
- **QUICKSTART.md** - Get started in 5 minutes
- **DEPLOYMENT.md** - Deployment instructions
- **TROUBLESHOOTING.md** - Common issues
- **Code comments** - Explain complex logic
- **Docstrings** - Document functions/classes
- **API docs** - Auto-generated by FastAPI at `/docs`

### Documentation Standards

```markdown
# Clear Headings

Use clear, descriptive headings.

## Code Examples

Always provide working code examples:

\`\`\`python
from neuro_ai_client import NeuroAIClient

client = NeuroAIClient()
client.login("user", "pass")
\`\`\`

## Link to Resources

[Related Documentation](path/to/doc.md)
```

## 🤝 Getting Help

- **Discord/Slack** - Community chat
- **GitHub Issues** - Report bugs, request features
- **GitHub Discussions** - Ask questions
- **Email** - For urgent matters

## 📝 Commit Message Format

Follow conventional commits:

```
<type>[optional scope]: <description>

[optional body]

[optional footer]
```

Examples:
```
feat: add image generation with Hugging Face
fix: resolve chat history display issue
docs: add deployment guide
test: add integration tests for file upload
refactor: simplify orchestrator logic
```

## 🎯 Priority Areas for Contribution

These areas are prioritized:

1. **Performance Optimization** - Faster chat responses
2. **More Languages** - Spanish NLU improvements
3. **Web Search** - Integrate web search API
4. **Caching** - Response caching system
5. **Multi-language UI** - Frontend translations
6. **Database** - PostgreSQL migration guides

## ✅ Contribution Checklist

Before submitting a PR:

- [ ] Code follows PEP 8 style guide
- [ ] Type hints added to new code
- [ ] Docstrings added to functions/classes
- [ ] Unit tests written and passing
- [ ] No hardcoded values (use config)
- [ ] Error handling implemented
- [ ] Documentation updated
- [ ] No console.log/print statements (except config)
- [ ] Pre-commit hooks pass
- [ ] Commit messages follow conventional commits

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [pytest Documentation](https://docs.pytest.org/)
- [React Native Docs](https://reactnative.dev/)

---

**Thank you for contributing to Neuro AI!** 🚀

Let us know if you have any questions or need clarification on anything.
