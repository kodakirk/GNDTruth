# 📚 GNDTruth VP V4 - Complete User Guide

## 🚀 Quick Start

### Starting the Application

```bash
# Navigate to project directory
cd c:\Users\DAS_ADMIN\gndtruth_vp_v4

# Start all services
docker compose up -d

# Check status
docker compose ps
```

### Accessing the Application

- **Web Interface:** http://localhost:8501
- **API Documentation:** http://localhost:8000/docs
- **API Base URL:** http://localhost:8000

---

## 🎯 Using the Web Interface

### 1. Open the Application

Navigate to http://localhost:8501 in your web browser.

### 2. Analyze a Paper

#### **Step 1: Enter a Paper ID**

The application accepts multiple formats:

**arXiv Papers:**
- With prefix: `arXiv:1706.03762`
- Without prefix: `1706.03762`

**DOI Format:**
- Example: `10.18653/v1/N18-1202`

**Semantic Scholar ID:**
- Example: `204e3073870fae3d05bcbc2f6a8e263d9b72e776`

#### **Step 2: Select Citation Count**

Choose how many citations to analyze:
- **5-10 citations:** Quick analysis (~5-10 seconds)
- **20 citations:** Standard analysis (~10-15 seconds)
- **50+ citations:** Comprehensive analysis (~30-60 seconds)

#### **Step 3: Click "Analyze"**

The system will:
1. Fetch citations from Semantic Scholar
2. Classify each citation using AI
3. Calculate consensus score
4. Display results with explanations

### 3. Understanding Results

#### **Consensus Score**

A number between -1 and 1:
- **0.7 to 1.0:** Strong support
- **0.3 to 0.7:** Moderate support
- **-0.3 to 0.3:** Neutral/Mixed
- **-1.0 to -0.3:** Challenges findings

#### **Citation Classifications**

- **Support:** Validates or confirms findings
- **Extend:** Builds upon or expands the work
- **Neutral:** References without taking a position
- **Refute:** Challenges or contradicts findings

#### **Confidence Scores**

Each classification includes a confidence score (0-1):
- **0.7-1.0:** High confidence
- **0.4-0.7:** Medium confidence
- **0.0-0.4:** Low confidence (limited context)

---

## 🔊 Text-to-Speech Features

### Using TTS in the Web Interface

1. After analyzing a paper, each citation has a "Listen" button
2. Click to hear the citation read aloud
3. Audio plays directly in your browser

### Voice Quality

- **Voice:** Rachel (professional, clear)
- **Optimized for:** Academic content
- **Format:** MP3, 128 kbps

---

## ✔️ Solana Verification (Simulation)

### What is Solana Verification?

A blockchain-based trust layer that records expert validations immutably.

### How to Use

1. After analyzing a paper, each citation has a **"Verify on Solana ✔️"** button
2. Click to submit the classification to the blockchain (simulated)
3. Watch the confirmation progress (0-32 blocks)
4. View transaction details

### Transaction Information

The simulation shows:
- **Transaction Hash:** Unique identifier
- **Network:** Solana Devnet
- **Program:** GNDTruth Citations v1
- **Confirmations:** Real-time progress
- **Data:** Paper ID, citation ID, classification

---

## 📊 Viewing Analytics (Snowflake)

All analyses are automatically logged to Snowflake for long-term tracking.

### Access Your Data

1. Go to: https://app.snowflake.com/isvtdmy/dd47112/
2. Navigate to Worksheets
3. Use the database: `GNDTRUTH`

### Example Queries

```sql
-- View all analyses
USE DATABASE GNDTRUTH;
USE SCHEMA PUBLIC;

SELECT * FROM paper_analysis
ORDER BY analyzed_at DESC
LIMIT 10;

-- Get consensus trends
SELECT
  paper_id,
  AVG(consensus_score) as avg_consensus,
  COUNT(*) as analysis_count
FROM paper_analysis
GROUP BY paper_id
ORDER BY analysis_count DESC;

-- View citation details
SELECT
  pa.paper_id,
  cd.citing_paper_id,
  cd.polarity,
  cd.confidence,
  cd.analyzed_at
FROM paper_analysis pa
JOIN citation_details cd ON pa.paper_id = cd.paper_id
ORDER BY cd.analyzed_at DESC
LIMIT 50;
```

---

## 🎪 Recommended Papers to Try

### Famous AI/ML Papers

| Paper ID | Title | Why Try It |
|----------|-------|------------|
| `1706.03762` | Attention is All You Need | Foundational Transformer paper |
| `2010.11929` | CLIP | OpenAI's image-text model |
| `1810.04805` | BERT | Google's language model |
| `1409.0473` | Neural Machine Translation | Seq2seq with attention |
| `1512.03385` | ResNet | Deep residual learning |

### Recent Papers

Find recent papers at:
- https://arxiv.org/list/cs.AI/recent
- https://semanticscholar.org/

---

## ⚙️ Common Operations

### Viewing Logs

```bash
# View all logs
docker compose logs

# Follow logs in real-time
docker compose logs -f

# View specific service logs
docker compose logs api
docker compose logs ui

# View last 50 lines
docker compose logs --tail 50
```

### Restarting Services

```bash
# Restart all services
docker compose restart

# Restart specific service
docker compose restart api
docker compose restart ui

# Full rebuild (after code changes)
docker compose down
docker compose up --build -d
```

### Stopping the Application

```bash
# Stop services (keeps containers)
docker compose stop

# Stop and remove containers
docker compose down

# Stop, remove, and clean up volumes
docker compose down -v
```

---

## 🔧 Troubleshooting

### Issue: Cannot connect to http://localhost:8501

**Solution:**
```bash
# Check if containers are running
docker compose ps

# If not running, start them
docker compose up -d

# Check logs for errors
docker compose logs ui
```

### Issue: API returns errors

**Solution:**
```bash
# Check API logs
docker compose logs api

# Verify API is healthy
curl http://localhost:8000/

# Restart API if needed
docker compose restart api
```

### Issue: Analysis takes too long

**Causes:**
- Semantic Scholar rate limiting (1 req/sec)
- Large number of citations
- Network latency

**Solution:**
- Start with fewer citations (5-10)
- Wait between analyses (2-3 seconds)

### Issue: TTS not working

**Check:**
```bash
# Verify ElevenLabs API key
docker compose exec api env | grep ELEVEN_LABS_API_KEY

# Check API logs for TTS errors
docker compose logs api | grep TTS
```

### Issue: Snowflake not logging

**Check:**
```bash
# Verify Snowflake credentials
docker compose exec api env | grep SNOWFLAKE

# Check for Snowflake logs
docker compose logs api | grep SNOWFLAKE
```

---

## 📈 Performance Tips

### For Faster Analysis

1. **Start with fewer citations:** Use 5-10 for quick tests
2. **Use popular papers:** They have better metadata
3. **Allow time between requests:** Respect rate limits

### For Better Results

1. **Use more citations:** 20-50 gives more reliable consensus
2. **Check confidence scores:** Focus on high-confidence classifications
3. **Read explanations:** AI provides reasoning for each classification

---

## 🔒 Security Notes

### API Keys

All API keys are stored in the `.env` file:
- ✅ **OPENROUTER_API_KEY:** Required for analysis
- ✅ **ELEVEN_LABS_API_KEY:** Required for TTS
- ✅ **SNOWFLAKE credentials:** Required for analytics

**Never commit `.env` to version control!**

### Ports

The application uses:
- `8501` - Web UI (publicly accessible)
- `8000` - API (localhost only by default)

---

## 🎓 Advanced Usage

### Running Multiple Analyses

```bash
# Analyze a batch of papers
for paper in "1706.03762" "2010.11929" "1810.04805"; do
  echo "Analyzing $paper..."
  curl -X POST "http://localhost:8000/analyze" \
    -H "Content-Type: application/json" \
    -d "{\"paper_id\": \"$paper\", \"max_citations\": 10}" \
    > "results_$paper.json"
  sleep 5  # Respect rate limits
done
```

### Custom API Integration

See [API_EXAMPLES.md](API_EXAMPLES.md) for:
- Python examples
- JavaScript/Node.js examples
- Error handling
- Batch processing

---

## 📞 Support

### Resources

- **API Documentation:** http://localhost:8000/docs
- **Example API Calls:** See [API_EXAMPLES.md](API_EXAMPLES.md)
- **Project Repository:** Check README.md

### Getting Help

If you encounter issues:

1. Check the logs: `docker compose logs`
2. Verify all containers are running: `docker compose ps`
3. Check API health: `curl http://localhost:8000/`
4. Restart services: `docker compose restart`

---

## 🎉 Quick Reference

### Essential Commands

```bash
# Start application
docker compose up -d

# Check status
docker compose ps

# View logs
docker compose logs -f

# Stop application
docker compose down

# Rebuild after changes
docker compose up --build -d
```

### Access Points

| Service | URL |
|---------|-----|
| Web Interface | http://localhost:8501 |
| API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Snowflake | https://app.snowflake.com/isvtdmy/dd47112/ |

### Example Paper IDs

- `1706.03762` - Transformer
- `2010.11929` - CLIP
- `1810.04805` - BERT
- `10.18653/v1/N18-1202` - DOI example

---

**Happy Analyzing! 🔬📊**
