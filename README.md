# test-api

Mock drink-ordering webhook (Flask) for testing an AI agent / n8n workflow.
EU / Croatian product catalog. Deploys to Vercel as a serverless function.

## Endpoints
- `GET /health` -> `{"status":"ok"}`
- `GET /webhook?query=sprite` -> single order line
- `GET /webhook?query=sprite,coke` -> multiple order lines

## Deploy
Import this repo into Vercel. `vercel.json` handles the Python runtime.
