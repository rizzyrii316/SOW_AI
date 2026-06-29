# AI-Powered ServiceNow Interaction Recommendation System

Production-ready starter for real-time recommendations in Service Operations Workspace (SOW):
- Similar historical incidents/interactions
- Historical resolutions
- Recommended next steps
- Suggested resolution notes/code
- Confidence score + feedback loop

## Quick Start

1. Create environment:
```powershell
cd "C:\Users\asus\OneDrive\Documents\Dummy sow tickets\backend"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Configure env:
```powershell
copy .env.example .env
```
Update `.env` values. Real LLM recommendations are enabled by default with Ollama:
```env
LLM_PROVIDER=ollama
LLM_TIMEOUT_SECONDS=180
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=phi3:mini
```

Start Ollama and pull the model before running the API:
```powershell
ollama pull phi3:mini
ollama serve
```

To use OpenAI instead:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4o-mini
```

3. Build initial index:
```powershell
python .\scripts\index_closed_tickets.py --full
```

4. Run API:
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

5. Import ServiceNow scripts from:
- `servicenow/server/*`
- `servicenow/workspace/*`

See `docs/deployment.md` and `docs/architecture.md`.
