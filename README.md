# PiAxis – Architectural Detail Search (Junior Engineer Assignment)

This project implements the PiAxis junior engineer assignment using:

- **Backend**: Python + FastAPI
- **Frontend**: Next.js (TypeScript, App Router)
- **Data**: In‑memory JSON objects (no database)

The goal is a small, readable codebase with strong, predictable search logic rather than a fully styled product.

---

## 1. Project Structure

```text
piaxis/
├── backend/
│   ├── main.py          # FastAPI app and /search endpoint
│   ├── search.py        # Search, scoring, and ranking logic
│   └── data.py          # In‑memory dataset and usage rules
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx     # Main UI: form + results
│   │   └── layout.tsx   # Root layout
│   ├── components/
│   │   └── SearchForm.tsx
│   ├── services/
│   │   └── api.ts       # Typed client for POST /search
│   ├── package.json
│   └── tsconfig.json
│
└── README.md
```

---

## 2. Setup Instructions

### 2.1. Prerequisites

- **Python** 3.10+ (for FastAPI backend)
- **Node.js** 18+ and **npm** (for Next.js frontend)

### 2.2. Backend Setup (FastAPI)

From the project root (`piaxis`):

```bash
python -m venv venv
venv\Scripts\activate         # Windows PowerShell / cmd

pip install -r backend/requirements.txt
```

Run the backend:

```bash
uvicorn backend.main:app --reload
```

This starts the API at `http://127.0.0.1:8000`.

You can inspect it via the interactive docs:

- `http://127.0.0.1:8000/docs`

### 2.3. Frontend Setup (Next.js)

From the `frontend` folder:

```bash
cd frontend
npm install next react react-dom typescript @types/react @types/react-dom

npm run dev
```

This starts the frontend at `http://localhost:3000`.

> The frontend expects the backend at `http://localhost:8000` (configured in `frontend/services/api.ts`).

---

## 3. How to Run the Application

1. **Start the backend** (from project root):

   ```bash
   venv\Scripts\activate
   uvicorn backend.main:app --reload
   ```

2. **Start the frontend** (in another terminal):

   ```bash
   cd frontend
   npm run dev
   ```

3. **Use the app**:

   - Open `http://localhost:3000`.
   - Enter a **query** (e.g. `window drip`).
   - Optionally pick:
     - **Host Element** (Window / External Wall / Internal Wall)
     - **Adjacent Element** (External Wall / Slab / Floor)
     - **Exposure** (External / Internal)
   - Click **Search**.
   - The top 5 matching details are shown with:
     - `title`
     - `score`
     - `explanation`

---

## 4. Example API Request

### 4.1. Request

Endpoint: `POST /search`

```json
{
  "query": "window drip",
  "host_element": "Window",
  "adjacent_element": "External Wall",
  "exposure": "External"
}
```

All fields are optional. The API behaves correctly when:

- Only `query` is provided
- Only context (`host_element` / `adjacent_element` / `exposure`) is provided
- Both query and context are provided
- Only partial context is provided

### 4.2. Response (shape)

```json
{
  "results": [
    {
      "detail_id": 2,
      "title": "Window Sill Detail with Drip",
      "score": 8,
      "explanation": "matched query in title; matched query in tags; host_element=Window; adjacent_element=External Wall; exposure=External"
    }
  ]
}
```

Each result includes:

- `detail_id`
- `title`
- `score`
- `explanation` – a short description of *why* this detail was returned.

---

## 5. Scoring Logic (Search & Ranking)

The system uses a simple **hybrid ranking model** combining:

- Keyword matching
- Fuzzy similarity
- Contextual rule matching

### 5.1. Text Matching

For each detail, we search the **normalized**:

- `title`
- `tags`
- `description`

Given a query like `"window drip"`, we:

- Tokenize query into words: `["window", "drip"]`
- For each token:
  - `token in title` → **+3** per hit
  - `token in any tag` (or equals a tag) → **+2** per hit
  - `token in description` → **+1** per hit

This makes title matches strongest, then tags, then description.

### 5.2. Fuzzy Matching (Typos / Similar Words)

To support small spelling mistakes and partial words, we use `difflib.SequenceMatcher`:

- For each query token, we compare it to words from:
  - `title`
  - `description`
  - `tags`
- We compute a similarity ratio in `[0, 1]` and apply:
  - **≥ 0.80** → strong similarity → **+2**
  - **0.60 – 0.79** → weak similarity → **+1**

This helps queries like `"windo drp"` still find *Window Sill Detail with Drip*.

### 5.3. Context Matching

We use the **Detail Usage Rules** table to match:

- `host_element`
- `adjacent_element`
- `exposure`

Case-insensitive exact matches:

- `host_element` match → **+4**
- `adjacent_element` match → **+3**
- `exposure` match → **+2**

If a field is not provided, it contributes 0 (neutral).

### 5.4. Final Score & Ranking

For each detail:

- `score = text_score + fuzzy_score + context_score`
- Results are sorted **descending** by score (and by title for tie‑breaking).
- Only the **top 5** results are returned.

If the user provides absolutely no input (no query and no context), the API returns an empty `results` list instead of guessing.

---

## 6. Engineering Questions

Answers are intentionally short and practical, as requested.

### 1. If this system needed to support 100,000+ details, what changes would you make?

- **Indexing**: Add an inverted index or use a lightweight search engine (e.g. SQLite FTS, Meilisearch, or Elasticsearch) for text fields.  
- **Pre‑computed fields**: Normalize and tokenize text once at ingest time to avoid doing it per request.  
- **Pagination & limits**: Keep returning only the top N results and avoid scanning all documents in memory for every query.

### 2. What improvements would you make to the search or ranking logic in a production system?

- **Better text scoring**: Replace simple counts with a BM25‑style scoring function, and add embeddings for semantic retrieval (RAG‑style search).  
- **Field weighting tuning**: Calibrate weights for title/tags/description/context using click‑through or relevance feedback.  
- **Query understanding**: Add basic query normalization (singular/plural, synonyms) so similar phrases map to the same intent.

### 3. What additional data or signals could help improve recommendation quality?

- **Usage analytics**: Clicks, saves, and “used in project” events to learn which details are actually useful.  
- **User context**: Role (architect vs. drafter), project type, and region to personalize results.  
- **Detail metadata**: Version, vendor, material, and performance ratings to break ties between similar details.

### 4. If this API became a shared service used by multiple applications, what changes would you make to its architecture?

- **Clear versioned contract**: Version the API (`/v1/search`) and formalize the schema to avoid breaking downstream apps.  
- **Security & governance**: Add authentication/authorization, rate limiting, and request logging per client.  
- **Scalability**: Deploy behind a load balancer, add caching for hot queries, and make the search engine a separate internal service.

### 5. What would you change if this system needed to support AI‑based recommendations in the future?

- **Richer embeddings**: Store vector embeddings of details and queries to support semantic search.  
- **Feedback loop**: Log user interactions and feed them into a model that can re‑rank or recommend related details.  
- **Hybrid pipeline**: Keep the current deterministic scoring as a fast first pass, then let an AI model refine the top candidates.

