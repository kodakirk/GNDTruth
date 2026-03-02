# ⚡ GNDTruth - Quick Start Guide

## 🚀 Start in 30 Seconds

```bash
# 1. Navigate to project
cd c:\Users\DAS_ADMIN\gndtruth_vp_v4

# 2. Start everything
docker compose up -d

# 3. Open browser to:
#    http://localhost:8501
```

## 🎯 Quick Demo

### Using the Web Interface

1. **Go to:** http://localhost:8501
2. **Enter paper ID:** `1706.03762`
3. **Set citations:** `10`
4. **Click:** "Analyze"
5. **Wait:** ~10 seconds
6. **View:** Results with consensus score!

### Using the API

```bash
# Quick analysis
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"paper_id": "1706.03762", "max_citations": 5}'

# Generate speech
curl -X POST "http://localhost:8000/tts" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This citation supports the findings",
    "voice_id": "21m00Tcm4TlvDq8ikWAM"
  }' \
  -o speech.mp3
```

## 📋 Famous Papers to Try

| arXiv ID | Paper |
|----------|-------|
| `1706.03762` | Attention is All You Need (Transformer) |
| `2010.11929` | CLIP (OpenAI) |
| `1810.04805` | BERT (Google) |
| `1409.0473` | Neural Machine Translation |

## 🔧 Essential Commands

```bash
# Check status
docker compose ps

# View logs
docker compose logs -f

# Restart
docker compose restart

# Stop
docker compose down

# Rebuild
docker compose up --build -d
```

## 📊 View Your Data in Snowflake

1. Go to: https://app.snowflake.com/isvtdmy/dd47112/
2. Open a Worksheet
3. Run:
```sql
USE DATABASE GNDTRUTH;
SELECT * FROM paper_analysis ORDER BY analyzed_at DESC;
```

## 🌐 URLs

| Service | URL |
|---------|-----|
| **Web App** | http://localhost:8501 |
| **API Docs** | http://localhost:8000/docs |
| **API** | http://localhost:8000 |
| **Snowflake** | https://app.snowflake.com/isvtdmy/dd47112/ |

## ✨ Features

- ✅ Paper citation analysis
- ✅ AI-powered classification
- ✅ Consensus scoring
- ✅ Text-to-speech (ElevenLabs)
- ✅ Snowflake analytics
- ✅ Solana blockchain simulation

## 🆘 Troubleshooting

**Problem:** Can't access http://localhost:8501

**Solution:**
```bash
docker compose ps              # Check if running
docker compose logs ui         # Check for errors
docker compose restart ui      # Restart if needed
```

**Problem:** API not responding

**Solution:**
```bash
curl http://localhost:8000/    # Test API
docker compose logs api        # Check logs
docker compose restart api     # Restart
```

## 📖 Full Documentation

- **Complete Guide:** [USER_GUIDE.md](USER_GUIDE.md)
- **API Examples:** [API_EXAMPLES.md](API_EXAMPLES.md)

---

**That's it! You're ready to analyze papers! 🎉**
