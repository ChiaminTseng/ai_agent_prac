# Sweet Layers AI Demo

Sweet Layers is a full stack portfolio demo of a multi-agent AI architecture with MCP integration. A FastAPI backend wraps an existing Gemini-powered triage agent, sales agent, support agent, and MCP tool caller. The frontend is two plain HTML pages: a project landing page and a cake shop chat demo.

## What it demonstrates

- A triage agent classifies each customer message as sales or support.
- A specialist agent handles the response.
- The selected agent fetches real menu or order data from an MCP server.
- The chat UI shows a visible Sales agent or Support agent badge on every bot reply.

## Project files

- `main.py` - FastAPI app with `/chat` and `/health`
- `triage_agent.py` - existing async agent logic
- `cake_shop_server.py` - existing MCP server with `get_menu()` and `get_order_status(order_id)`
- `index.html` - landing page
- `cake.html` - cake shop and chat page
- `requirements.txt` - Python dependencies
- `Procfile` - Railway start command
- `.env.example` - environment variable template

## Run locally

1. Create a virtual environment.

```bash
python -m venv .venv
```

2. Activate it.

```bash
.venv\Scripts\activate
```

3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Create `.env` from `.env.example` and add your Google AI Studio API key.

```env
GEMINI_API_KEY=your_key_here
```

5. Start the backend.

```bash
uvicorn main:app --reload --port 8000
```

6. Open `index.html` in your browser, then click through to `cake.html`.

When opened locally, the frontend calls `http://localhost:8000/chat`.

## Production backend URL

If the static frontend is hosted separately from the FastAPI backend, set this before the page script runs:

```html
<script>
  window.SWEET_LAYERS_API_URL = "https://your-railway-app.up.railway.app";
</script>
```

If the frontend and backend share one origin, no extra config is needed.

## Deploy to Railway

1. Push the project to GitHub.
2. Create a new Railway project from the repository.
3. Add the environment variable `GEMINI_API_KEY`.
4. Railway will use the `Procfile` command:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

5. After deployment, check:

```text
https://your-railway-app.up.railway.app/health
```

It should return:

```json
{ "status": "ok" }
```

## Example questions

Sales:

- What cakes are on the menu?
- How much is the cheesecake?
- Which cakes are gluten free?

Support:

- Where is order ORD001?
- Can you check ORD002?
- Is ORD003 ready for pickup?
