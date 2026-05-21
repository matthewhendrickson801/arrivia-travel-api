# Quick Start Guide

## Setup (5 minutes)

```bash
# 1. Navigate to project
cd arrivia-travel-api

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Verify installation
python -c "import fastapi; import mcp; print('✅ All dependencies installed')"
```

## Run the API (1 minute)

```bash
# Start the FastAPI server
python main.py

# You should see:
# INFO:     Started server process
# INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Open in browser:** http://localhost:8000/docs

## Run the Demo (1 minute)

```bash
# In a NEW terminal (keep API running)
cd arrivia-travel-api
source venv/bin/activate  # Activate venv again

# Run the CLI demo
python cli_demo.py
```

You should see beautiful colored output showing:
- Member profiles
- Partner configurations
- Personalized recommendations
- Rules applied

## Run Tests (1 minute)

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Open coverage report
open htmlcov/index.html  # macOS
# or
# xdg-open htmlcov/index.html  # Linux
```

## Test the MCP Server (Optional)

```bash
# Start the MCP server
python mcp_server.py

# In another terminal, you can test with MCP inspector
# (requires MCP inspector tool)
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'fastapi'"
**Fix:** Make sure you activated the virtual environment and ran `pip install -r requirements.txt`

### "Address already in use" when starting API
**Fix:** Another process is using port 8000
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9

# Or use a different port
uvicorn main:app --port 8001
```

### CLI demo shows "API is not running"
**Fix:** Make sure the API is running in another terminal
```bash
# Check if API is running
curl http://localhost:8000/health
```

### Tests fail with import errors
**Fix:** Make sure you're in the project directory and venv is activated
```bash
cd arrivia-travel-api
source venv/bin/activate
pytest tests/ -v
```

## Project Structure

```
arrivia-travel-api/
├── main.py                 # FastAPI application
├── mcp_server.py          # MCP server for AI agents
├── cli_demo.py            # CLI demonstration tool
├── requirements.txt       # Python dependencies
├── README.md              # Full documentation
├── models/                # Data models
│   ├── member.py
│   ├── partner.py
│   └── recommendation.py
├── services/              # Business logic
│   ├── member_service.py
│   ├── partner_config_service.py
│   └── recommendation_engine.py
└── tests/                 # Test suite
    └── test_api.py
```

## API Endpoints

**GET /** - Service info  
**GET /health** - Health check  
**GET /member/{member_id}** - Get member profile  
**GET /partner/{partner_id}/config** - Get partner config  
**POST /recommendations** - Generate recommendations  

## Example API Call

```bash
# Get member profile
curl http://localhost:8000/member/member_001

# Get partner config
curl http://localhost:8000/partner/partner_bank_a/config

# Generate recommendations
curl -X POST http://localhost:8000/recommendations \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": "member_001",
    "partner_id": "partner_bank_a"
  }'
```

## Next Steps

1. ✅ Run the API
2. ✅ Run the demo
3. ✅ Run the tests
4. 📹 Record video walkthrough
5. 📦 Zip and submit

See SUBMISSION_CHECKLIST.md for full submission guide.

---

**Need help?** Check README.md for detailed documentation.
