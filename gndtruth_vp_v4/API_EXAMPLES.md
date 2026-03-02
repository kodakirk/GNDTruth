# GNDTruth API Examples

## 1. Health Check

```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "service": "GNDTruth API",
  "version": "1.0.0",
  "status": "operational"
}
```

---

## 2. Analyze a Paper

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "paper_id": "1706.03762",
    "max_citations": 10
  }'
```

**Response Example:**
```json
{
  "paper_id": "1706.03762",
  "counts": {
    "support": 3,
    "refute": 0,
    "extend": 5,
    "neutral": 2
  },
  "items": [
    {
      "citing_paper_id": "abc123...",
      "title": "Paper Title",
      "polarity": "extend",
      "confidence": 0.8,
      "explanation": "This paper builds upon..."
    }
  ],
  "consensus_score": 0.75,
  "analyzed_at": "2025-11-02T17:00:00+00:00"
}
```

---

## 3. Text-to-Speech (TTS)

```bash
curl -X POST "http://localhost:8000/tts" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "This citation supports the original findings",
    "voice_id": "21m00Tcm4TlvDq8ikWAM"
  }' \
  -o citation_audio.mp3
```

**Available Voice IDs:**
- `21m00Tcm4TlvDq8ikWAM` - Rachel (default)
- `EXAVITQu4vr4xnSDxMaL` - Bella
- `pNInz6obpgDQGcFmaJgB` - Adam

---

## 4. Multiple Analyses (Batch)

```bash
# Analyze multiple papers
for paper in "1706.03762" "2010.11929" "1810.04805"; do
  echo "Analyzing $paper..."
  curl -X POST "http://localhost:8000/analyze" \
    -H "Content-Type: application/json" \
    -d "{\"paper_id\": \"$paper\", \"max_citations\": 5}" \
    > "results_$paper.json"
  sleep 2
done
```

---

## 5. Using Python

```python
import requests

# Analyze a paper
response = requests.post(
    "http://localhost:8000/analyze",
    json={
        "paper_id": "1706.03762",
        "max_citations": 10
    }
)

data = response.json()
print(f"Consensus Score: {data['consensus_score']}")
print(f"Total Citations: {len(data['items'])}")

# Generate audio
tts_response = requests.post(
    "http://localhost:8000/tts",
    json={
        "text": "This paper presents the Transformer architecture",
        "voice_id": "21m00Tcm4TlvDq8ikWAM"
    }
)

with open("output.mp3", "wb") as f:
    f.write(tts_response.content)
```

---

## 6. Using JavaScript/Node.js

```javascript
// Analyze a paper
const response = await fetch('http://localhost:8000/analyze', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    paper_id: '1706.03762',
    max_citations: 10
  })
});

const data = await response.json();
console.log(`Consensus: ${data.consensus_score}`);

// Generate TTS
const ttsResponse = await fetch('http://localhost:8000/tts', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: 'Citation text here',
    voice_id: '21m00Tcm4TlvDq8ikWAM'
  })
});

const audioBlob = await ttsResponse.blob();
```

---

## Request Parameters

### `/analyze` endpoint

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| paper_id | string | Yes | - | DOI, arXiv ID, or Semantic Scholar ID |
| max_citations | integer | No | 20 | Number of citations to analyze (1-100) |

### `/tts` endpoint

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| text | string | Yes | Text to convert to speech |
| voice_id | string | Yes | ElevenLabs voice ID |

---

## Error Handling

```bash
# Example: Invalid paper ID
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"paper_id": "invalid", "max_citations": 5}'

# Returns empty results gracefully:
# {
#   "paper_id": "invalid",
#   "counts": {"support": 0, "refute": 0, "extend": 0, "neutral": 0},
#   "items": [],
#   "consensus_score": 0.0
# }
```

---

## Rate Limits

- **Semantic Scholar:** 1 request/second (free tier)
- **OpenRouter:** 2 requests/second (Gemini 2.5 Flash)
- **ElevenLabs:** Depends on your plan

The API automatically respects these limits.
