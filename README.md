# RAG System

A production-ready Retrieval-Augmented Generation (RAG) system built with FastAPI and LangGraph, featuring a Streamlit chat interface.

## 🚀 Features

- **Multiple LLM Providers**: OpenAI, Anthropic Claude, AWS Bedrock, and Ollama
- **Multiple Embedding Providers**: OpenAI, AWS Bedrock, and Ollama
- **Multiple Vector Databases**: Qdrant, Milvus, and PostgreSQL with pgvector
- **Vision Language Model Support**: Image analysis with multimodal models
- **LangGraph Integration**: Sophisticated RAG pipeline using LangGraph
- **Configurable Logging**: Loguru or standard file logging
- **Full CRUD Operations**: Document management in vector database
- **Streamlit Chat Interface**: User-friendly chat UI with image upload
- **Docker Support**: Full Docker and docker-compose setup

## 📁 Project Structure

```
rag-poc/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── health.py          # Health check endpoints
│   │   │       ├── image_analysis.py  # Image analysis endpoints
│   │   │       ├── rag.py             # RAG query endpoints
│   │   │       └── vector_db.py       # Document CRUD endpoints
│   │   ├── core/
│   │   │   ├── llm/                   # LLM providers
│   │   │   ├── embeddings/            # Embedding providers
│   │   │   ├── vector_db/             # Vector DB providers
│   │   │   ├── logging/               # Logger providers
│   │   │   └── rag/                   # LangGraph RAG implementation
│   │   ├── models/
│   │   │   ├── requests.py            # Pydantic request models
│   │   │   └── responses.py           # Pydantic response models
│   │   ├── config.py                  # Application configuration
│   │   ├── dependencies.py            # FastAPI dependency injection
│   │   └── main.py                    # FastAPI application
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── app.py                         # Streamlit application
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## 🛠️ Installation

### Prerequisites

- Python 3.11+
- Docker and Docker Compose (optional)

### Local Development

1. **Clone the repository**
   ```bash
   cd rag-poc
   ```

2. **Set up the backend**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Set up the frontend**
   ```bash
   cd ../frontend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   ```

4. **Start a vector database** (e.g., Qdrant)
   ```bash
   docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
   ```

5. **Run the backend**
   ```bash
   cd backend
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Run the frontend** (in a new terminal)
   ```bash
   cd frontend
   streamlit run app.py
   ```

### Docker Deployment

1. **Copy environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

2. **Start with Qdrant (default)**
   ```bash
   docker-compose up -d
   ```

3. **Start with PostgreSQL/pgvector**
   ```bash
   docker-compose --profile pgvector up -d
   ```

4. **Start with Milvus**
   ```bash
   docker-compose --profile milvus up -d
   ```

5. **Start with Ollama (local LLM)**
   ```bash
   docker-compose --profile ollama up -d
   # Pull a model
   docker exec -it rag-ollama ollama pull llama3.2
   ```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | LLM provider (openai, claude, bedrock, ollama) | openai |
| `LLM_MODEL` | LLM model name | gpt-4o |
| `EMBEDDING_PROVIDER` | Embedding provider (openai, bedrock, ollama) | openai |
| `EMBEDDING_MODEL` | Embedding model name | text-embedding-3-small |
| `VECTOR_DB_PROVIDER` | Vector DB (qdrant, milvus, pgvector) | qdrant |
| `LOGGER_TYPE` | Logger type (loguru, file) | loguru |
| `HOST` | API host | 0.0.0.0 |
| `PORT` | API port | 8000 |

See `.env.example` for all available options.

## 📡 API Endpoints

### Health Check
- `GET /api/v1/health` - Full health check with component status
- `GET /api/v1/health/ping` - Simple ping endpoint

### Image Analysis
- `POST /api/v1/image/analyze` - Analyze images using vision LLM

### RAG
- `POST /api/v1/rag/query` - RAG query with optional images and chat history
- `POST /api/v1/rag/chat` - Simple chat endpoint

### Documents (CRUD)
- `POST /api/v1/documents` - Create a document
- `POST /api/v1/documents/bulk` - Bulk create documents
- `GET /api/v1/documents` - List documents with pagination
- `GET /api/v1/documents/{id}` - Get a specific document
- `PUT /api/v1/documents/{id}` - Update a document
- `DELETE /api/v1/documents/{id}` - Delete a document
- `POST /api/v1/documents/search` - Semantic search documents

## 📖 API Documentation

Once the backend is running, access:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## 🎨 Streamlit Interface

The Streamlit frontend provides:
- Chat interface with message history
- Image upload for multimodal queries
- Real-time context document display
- Document management sidebar
- RAG settings configuration
- API health monitoring

Access at: http://localhost:8501

## 🔌 Dependency Injection

The system uses a factory pattern for dependency injection:

```python
# LLM Providers
from app.core.llm import LLMFactory, OpenAIProvider, ClaudeProvider, BedrockProvider, OllamaProvider

# Embedding Providers
from app.core.embeddings import EmbeddingFactory, OpenAIEmbedding, BedrockEmbedding, OllamaEmbedding

# Vector DB Providers
from app.core.vector_db import VectorDBFactory, QdrantDB, MilvusDB, PgVectorDB

# Logger Providers
from app.core.logging import LoggerFactory, LoguruLogger, FileLogger
```

### Adding a New Provider

1. Create a new class inheriting from the base class
2. Implement all abstract methods
3. Register in the factory
4. Add configuration in `config.py`

## 🧪 Example Usage

### RAG Query with Image

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/rag/query",
    json={
        "query": "What does this image show?",
        "image_urls": ["data:image/jpeg;base64,/9j/4AAQ..."],
        "top_k": 5,
        "score_threshold": 0.7
    }
)
print(response.json())
```

### Add Document

```python
response = requests.post(
    "http://localhost:8000/api/v1/documents",
    json={
        "content": "Machine learning is a subset of artificial intelligence...",
        "metadata": {"source": "textbook", "topic": "ML"}
    }
)
print(response.json())
```

## 🐳 Docker Commands

```bash
# Build and start
docker-compose up -d --build

# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Restart specific service
docker-compose restart backend
```

## 📝 License

MIT License

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request
