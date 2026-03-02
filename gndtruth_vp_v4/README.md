# GNDTruth — Graphical & Network Deduction of Truth

**Version P (Production)** - A citation network analysis tool for determining scientific consensus on academic papers.

## Overview

GNDTruth analyzes academic papers by examining their citation network. It fetches citations from Semantic Scholar and uses AI (via OpenRouter) to classify how each citation relates to the original paper, helping researchers understand the scientific consensus around a publication.

## Features

- **Real-time Citation Analysis**: Fetches live citation data from Semantic Scholar API
- **AI-Powered Classification**: Uses Google's Gemini 2.5 Flash (paid model) to classify citations as:
  - **Support**: Citations that agree with or validate the paper's findings
  - **Extend**: Citations that build upon or extend the paper's work
  - **Neutral**: Citations that simply reference the paper
  - **Refute**: Citations that contradict or challenge the paper's findings
- **Consensus Score**: Calculates an overall consensus metric based on citation classifications
- **Rate Limiting**: Implements 1 RPS rate limiting for Semantic Scholar free tier
- **Interactive UI**: Streamlit-based web interface for easy analysis

## Architecture

### Backend (FastAPI)
- **Framework**: FastAPI
- **LLM Provider**: OpenRouter (Google Gemini 2.5 Flash - paid model)
- **Citation Source**: Semantic Scholar API
- **Rate Limiting**: 2 requests/second (paid tier)

### Frontend (Streamlit)
- **Framework**: Streamlit
- **Interface**: Clean, interactive dashboard with metrics and citation details

## Prerequisites

- Docker and Docker Compose
- **OpenRouter API Key with credits** (sign up at https://openrouter.ai/ and add $10+ credit)
- (Optional) Semantic Scholar API Key for higher rate limits

## Setup

### 1. Clone or Navigate to the Project

```bash
cd gndtruth_vp
```

### 2. Configure Environment Variables

Create or edit the `.env` file:

```bash
# Required: OpenRouter API Key
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Optional: Semantic Scholar API Key (increases rate limit)
SEMANTIC_SCHOLAR_API_KEY=
```

**Get an OpenRouter API Key:**
1. Visit https://openrouter.ai/
2. Sign up or log in
3. Navigate to API Keys section
4. Generate a new API key
5. Copy and paste it into the `.env` file

### 3. Run with Docker Compose

```bash
docker compose up --build
```

This will:
- Build the backend API container
- Build the frontend UI container
- Start both services with proper networking
- Apply health checks to ensure proper startup

### 4. Access the Application

- **Frontend UI**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Usage

1. Open http://localhost:8501 in your browser
2. Enter a paper ID in one of these formats:
   - **arXiv ID**: `1706.03762` (auto-converted to `arXiv:1706.03762`)
   - **DOI**: `10.1000/example`
   - **Semantic Scholar ID**: Look up papers at [semanticscholar.org](https://www.semanticscholar.org/)
3. Select the number of citations to analyze (5-50)
4. Click "Analyze Paper"
5. Review the consensus dashboard and individual citation classifications

**Popular Papers to Try:**
- `1706.03762` - "Attention is All You Need" (Transformer architecture)
- `2010.11929` - CLIP (OpenAI's image-text model)
- `1810.04805` - BERT (Google's language model)

## API Endpoints

### `GET /`
Health check endpoint

**Response:**
```json
{
  "service": "GNDTruth API",
  "version": "1.0.0",
  "status": "operational"
}
```

### `POST /analyze`
Analyze a paper's citation network

**Request:**
```json
{
  "paper_id": "1706.03762",
  "max_citations": 20
}
```

**Response:**
```json
{
  "paper_id": "1706.03762",
  "counts": {
    "support": 15,
    "refute": 0,
    "extend": 4,
    "neutral": 1
  },
  "items": [...],
  "consensus_score": 0.925,
  "analyzed_at": "2025-11-01T21:30:00Z"
}
```

## Rate Limiting

The application implements automatic rate limiting to comply with free tier limits:

### Semantic Scholar API
- **Free Tier**: 1 request per second (implemented in code)
- **With API Key**: Higher rate limits available
- The application automatically handles rate limiting

### OpenRouter API
- **Paid Model**: Using `google/gemini-2.5-flash` (requires account with credits)
- **Rate Limiting**: 2 RPS (0.5 seconds between requests)
- **Performance**: For 20 citations: ~10-11 seconds classification time
- **Requirements**: $10+ credit on OpenRouter account
- Automatic retry logic with exponential backoff for 429 errors

## Project Structure

```
gndtruth_vp/
├── backend/
│   ├── main.py           # FastAPI application
│   ├── models.py         # Pydantic models
│   ├── services.py       # Citation fetching & classification
│   └── requirements.txt  # Python dependencies
├── frontend/
│   ├── app.py           # Streamlit UI
│   └── requirements.txt # Python dependencies
├── Dockerfile.backend   # Backend container config
├── Dockerfile.frontend  # Frontend container config
├── docker-compose.yml   # Docker orchestration
├── .env                 # Environment variables (not in git)
└── README.md           # This file
```

## Key Improvements from MVP

1. **No Cached Data Required**: Fetches live data for any paper
2. **Rate Limiting**: Proper 1 RPS rate limiting for Semantic Scholar
3. **Better Error Handling**: Improved error messages and fallbacks
4. **Health Checks**: Docker health checks for reliable startup
5. **Better Model**: Using Gemini 2.5 Flash (paid model) with JSON mode for reliable, fast classification
6. **Improved UI**: Better documentation and user guidance
7. **API Documentation**: Auto-generated OpenAPI docs

## Troubleshooting

### "OPENROUTER_API_KEY environment variable is not set"
- Ensure `.env` file exists in the project root
- Verify the API key is correctly set (no extra spaces or newlines)
- Rebuild containers: `docker compose down && docker compose up --build`

### "No citations found for paper ID"
- Verify the paper ID is correct (try both arXiv ID and DOI formats)
- Some papers may not be indexed in Semantic Scholar
- Check if the paper has any citations

### Rate Limit Errors
- The app implements 1 RPS limit automatically
- Add a SEMANTIC_SCHOLAR_API_KEY to your `.env` for higher limits
- Reduce the number of citations to analyze

### Container Won't Start
- Check logs: `docker compose logs`
- Ensure ports 8000 and 8501 are not in use
- Verify Docker and Docker Compose are installed and running

## Development

### Running Locally (without Docker)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
cd ..
uvicorn backend.main:app --reload
```

**Frontend:**
```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

## License

This is an MVP/research project. Please add appropriate licensing before production use.

## Contributing

This is a research prototype. For production use, consider:
- Adding authentication
- Implementing caching for analyzed papers
- Adding database for result storage
- Implementing queue system for large batch processing
- Adding more robust error handling
- Comprehensive testing suite

## Support

For issues or questions, please check:
1. This README
2. API documentation at http://localhost:8000/docs
3. Application logs: `docker compose logs`
