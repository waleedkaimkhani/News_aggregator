# News Aggregator - Full Demo (Local, CPU-friendly)

This project is a runnable local demo of a news aggregation backend and frontend.
It fetches real RSS feeds, normalizes articles, computes embeddings (sentence-transformers),
uses a small demo bias classifier, clusters similar stories with FAISS, and shows results in the frontend.

## Requirements

- Docker and Docker Compose installed
- Enough disk space for Python package downloads (~1GB at first run)

## How to run

From the project root (where docker-compose.yml lives):

```bash
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend OpenAPI: http://localhost:8000/docs

Notes:
- The demo uses a small, synthetic bias training dataset for the classifier — meant for demo purposes only.
- All heavy models are CPU-operated; first run may take time to download Hugging Face model files.
- If you run into memory/time issues on low-end machines, consider increasing swap or running only backend or frontend separately.

## Features

- **Backend**:
  - Fetches and normalizes RSS feeds.
  - Computes embeddings using Sentence Transformers.
  - Classifies article bias using a demo logistic regression model.
  - Categorizes articles into predefined categories.
  - Clusters similar articles using cosine similarity.
  - Exposes RESTful APIs for clusters and health checks.

- **Frontend**:
  - Displays clusters of articles with bias scores and categories.
  - Provides a responsive and user-friendly interface.

## Testing

### Backend Tests

Run the following command to execute backend tests:

```bash
python -m unittest discover -s backend -p "test_*.py"
```

### Frontend Tests

Run the following command to execute frontend tests:

```bash
npm test
```

## Project Structure

```
news_aggregator_full/
├── backend/
│   ├── main.py               # Backend logic and API endpoints
│   ├── test_main.py          # Unit tests for backend
│   ├── requirements.txt      # Python dependencies
│   └── Dockerfile            # Backend Docker configuration
├── frontend/
│   ├── src/                  # React components and styles
│   ├── __tests__/            # Frontend tests
│   ├── package.json          # Frontend dependencies
│   └── Dockerfile            # Frontend Docker configuration
├── docker-compose.yml        # Docker Compose configuration
└── README.md                 # Project documentation

## License

This project is for demonstration purposes only and is not intended for production use.
```
