# GNDTruth v5 — Campus Edition

A citation-network analysis tool that determines scientific consensus on academic
papers. Runs entirely on-premises using **Mistral** (via Ollama) for AI
classification and **Semantic Scholar** for citation data.

## What it does

1. You enter a paper ID (arXiv, DOI) or title.
2. GNDTruth fetches its citations from Semantic Scholar.
3. A local Mistral model classifies every citation as **Support**, **Extend**,
   **Neutral**, or **Refute**.
4. A consensus score and trend analysis are displayed.
5. All analyses are saved so users can revisit their search history.

## Architecture

| Service | Role |
|---------|------|
| **Nginx** (port 80) | Reverse proxy — users hit `http://gndtruth.local` |
| **Streamlit** | Web frontend |
| **FastAPI** | REST API, auth, analysis orchestration |
| **Ollama + Mistral** | Local LLM inference (GPU-accelerated) |
| **PostgreSQL** | Users, sessions, search history |

All services run inside Docker Compose on a single Ubuntu server.

## Quick start (for development)

```bash
cp .env.example .env          # edit JWT_SECRET at minimum
docker compose up -d ollama
docker compose exec ollama ollama pull mistral
docker compose up -d --build
# open http://localhost
```

## Server deployment

See **[INSTALL.md](INSTALL.md)** for the full step-by-step guide covering:

- NVIDIA driver + CUDA setup
- Docker & NVIDIA Container Toolkit installation
- Pulling the Mistral model
- DNS configuration (mDNS `.local`, dnsmasq, or campus IT)
- systemd service for auto-start on reboot
- Firewall rules

## Configuration

All settings are in `.env` (see [.env.example](.env.example)):

| Variable | Default | Purpose |
|----------|---------|---------|
| `JWT_SECRET` | *(required)* | Token signing secret |
| `OLLAMA_MODEL` | `mistral` | Which Ollama model to use |
| `MONTHLY_ANALYSIS_LIMIT` | `500` | Per-user monthly cap |
| `SEMANTIC_SCHOLAR_API_KEY` | *(empty)* | Optional; raises rate limit |
| `ELEVEN_LABS_API_KEY` | *(empty)* | Optional text-to-speech |

