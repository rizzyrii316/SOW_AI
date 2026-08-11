# Deployment Steps

## 1. ServiceNow prep
- Create integration user with least privilege:
  - read on `interaction`, `incident`
  - create on `u_ai_recommendation_feedback` (or chosen feedback table)
- Create system properties:
  - `x_company.ai_reco.endpoint`
  - `x_company.ai_reco.api_key`
- For local ngrok testing, set `x_company.ai_reco.endpoint` to the public URL only, for example:
```text
https://implosion-repossess-populate.ngrok-free.dev
```
- Import Script Includes from:
  - `servicenow/server/ScriptInclude_SOWAIRecommendationAPI.js`
  - `servicenow/server/ScriptInclude_SOWAIRecoAjax.js`
- Add workspace client script:
  - `servicenow/workspace/ClientScript_InteractionLiveRecommendations.js`

## 2. Backend deploy
- Install dependencies in `backend/`.
- Configure `.env`.
- Verify ServiceNow REST credentials:
```powershell
python .\scripts\check_servicenow_auth.py
```
- Choose a real LLM provider:
```env
LLM_PROVIDER=ollama
LLM_TIMEOUT_SECONDS=180
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=phi3:mini
```
or:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4o-mini
```
- Run first full indexing job:
```powershell
python .\scripts\index_closed_tickets.py --full
```
- Start API:
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 3. Performance targets
- Keep `TOP_K=5`.
- Use `all-MiniLM-L6-v2` for low-latency embeddings.
- Schedule incremental indexing every 10-30 min.
- Enable warm process and in-memory cache.

## 4. Security
- Never embed credentials in client script.
- Rotate API key and ServiceNow password/token.
- Restrict backend ingress to ServiceNow egress IPs/VPN.
- Enable TLS and secret manager for credentials.

## 5. Incremental indexing pattern
- Persist last successful `sys_updated_on`.
- Query only updated closed tickets since checkpoint.
- Upsert by deterministic record hash.
