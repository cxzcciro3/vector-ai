# Vector-AI Semantic Engine

Vector-AI is a specialized internal microservice responsible for semantic document processing. It acts as the AI engine behind `vector-core`, providing text embedding generation, vector indexing, and semantic similarity search capabilities. 

This service is fully stateless and specialized. It contains no public user-facing endpoints, no user authentication, and no domain business logic.

## Architecture Context
`vector-ui` (Angular) -> `vector-core` (Spring Boot BFF) -> `vector-ai` (Django Engine) -> `FAISS` Vector Database

## Tech Stack
- **Python 3.10+**
- **Django 5+ & Django REST Framework**
- **FAISS** (Local Vector Database for fast similarity searches)
- **sentence-transformers** (`all-MiniLM-L6-v2` embedding model)

---

## Setup & Local Execution

### 1. Installation
Ensure you have Python installed. We highly recommend using a virtual environment based on the parent folder.
```bash
# Inside vector_ai directory
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Configuration
Create a `.env` file in the project root (`vector_ai/.env` alongside `manage.py`) and configure:
```env
VECTOR_DB_PATH=./data/faiss.index
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
API_KEY=internal-secret
```

### 3. Database Initialization
Vector-AI uses a local SQLite database (`data/` or root dir) to securely map textual `documentId` entries from vector-core into auto-incrementing FAISS-compatible integer IDs.
```bash
python manage.py makemigrations api
python manage.py migrate
```

### 4. Run the Server
```bash
python manage.py runserver 8000
```
*Note: The first time you start the server or trigger the index/search endpoints, the SentenceTransformers model will be downloaded automatically (approx. 80MB). Subsequent usages will load it directly from the cache.*

---

## Internal API Definition

Vector-AI expects the `API_KEY` to be passed in the HTTP Headers.
You can use `Authorization: Bearer <API_KEY>` or `X-API-Key: <API_KEY>`.

### 1. Index Document
**Endpoint:** `POST /vector/index`

**Payload:**
```json
{
  "documentId": "123",
  "text": "conteúdo processado do documento para ser fragmentado e indexado"
}
```
**Behavior:** Fragments the text into chunks of roughly 300 words, generates embeddings via `sentence-transformers`, stores the embeddings in the FAISS index, and maps them to the `documentId`.

### 2. Search Similar Vectors
**Endpoint:** `POST /vector/search`

**Payload:**
```json
{
  "query": "como funciona o sistema?",
  "topK": 10
}
```
**Response:**
```json
[
  {
    "documentId": "123",
    "text": "trecho relevante que responde a query",
    "score": 0.92
  }
]
```

### 3. Remove Document
**Endpoint:** `DELETE /vector/document/{documentId}`

**Behavior:** Removes all vectors (chunks) associated with the given `documentId` from both the SQLite metadata map and the FAISS `.index` file to ensure they no longer appear in search queries.

---

## Integration Notes for `vector-core` Backends
- `vector-core` must be the **sole client** of `vector-ai`. It must restrict public access to this service (e.g., using a private Docker network or strict firewalls).
- `vector-core` is strictly responsible for handling timeouts, circuit breakers, and connection retries.
- `vector-core` should gracefully catch any failed operations (such as `500 Internal Server Error` or `401 Unauthorized`) from `vector-ai` and MUST NEVER expose vector-ai's raw responses or traces to `vector-ui` without validation.
