# AI Compass Frontend

The Phase 5 prototype uses Vite, React 19, React Router 7, Tailwind CSS v4, and shadcn/ui components. It contains the home/search, evidence verdict, and Trust DB comparison screens.

## Run locally

Start the backend first from `backend/`:

```bash
.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Then run the frontend from `frontend/`:

```bash
npm install
npm run dev -- --host 0.0.0.0
```

The browser uses same-origin `/api` requests. Vite proxies those to the `VITE_API_BASE_URL` origin in `.env` (default `http://localhost:8000`), so browser code never calls localhost directly. For a separately hosted production API, configure `VITE_API_BASE_URL` to that API origin.

## Routes

- `/` — search, how-it-works, documented-risk records, and Arena top models when available.
- `/verdict` — displays the result passed in React Router navigation state; direct access without state shows an empty state.
- `/compare` — compares two or three Trust DB name/alias lookups.

The UI deliberately avoids classifier scores, wrapper similarity, charts, account features, and model claims. Heuristic values remain qualified and identity matches are not safety certifications.
