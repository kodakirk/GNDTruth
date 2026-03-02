# GNDTruth Quick Start Guide

Get up and running in 5 minutes!

## Step 1: Get Your OpenRouter API Key and Add Credits

1. Go to https://openrouter.ai/
2. Click "Sign Up" (or "Log In" if you have an account)
3. **Add credits**: Click "Credits" and add at least $10 (required for paid models)
4. Navigate to "API Keys" in your dashboard
5. Click "Create Key"
6. Copy the key (starts with `sk-or-v1-...`)

## Step 2: Configure the .env File

Open the `.env` file in the `gndtruth_vp` folder and add your API key:

```bash
OPENROUTER_API_KEY=sk-or-v1-your-key-here
SEMANTIC_SCHOLAR_API_KEY=
```

**Important**: Make sure there are no extra spaces or blank lines after the API key!

## Step 3: Start the Application

Open a terminal in the `gndtruth_vp` folder and run:

```bash
docker compose up --build
```

Wait for both containers to start. You'll see:
```
api-1  | INFO:     Application startup complete.
ui-1   | You can now view your Streamlit app in your browser.
```

## Step 4: Open the Web Interface

Open your browser and go to:

**http://localhost:8501**

## Step 5: Analyze Your First Paper

Try analyzing the famous "Attention is All You Need" paper:

1. The default paper ID (`1706.03762`) is already filled in
   - This is an arXiv ID that will be automatically converted to `arXiv:1706.03762`
2. Click the **"Analyze Paper"** button
3. **Wait ~10-11 seconds** for results (using paid model at 2 requests/second)
   - Watch the backend logs for progress updates
4. Explore the consensus dashboard and citation details!

**Note**: The application uses Google's Gemini 2.5 Flash (paid model), which requires an OpenRouter account with credits. Processing 20 citations takes approximately 10-11 seconds.

**Paper ID Formats Supported:**
- arXiv IDs: `1706.03762` (auto-converted to `arXiv:1706.03762`)
- DOIs: `10.1000/example`
- Semantic Scholar IDs: Look up papers at semanticscholar.org

## What to Try Next

### Different Papers
Try these paper IDs:
- `2010.11929` - CLIP (Contrastive Language-Image Pre-training)
- `1810.04805` - BERT
- `2303.08774` - GPT-4 Technical Report

### Adjust Settings
- Increase citations to analyze (more = more accurate, but slower)
- Note: Analysis time ≈ 0.5 seconds per citation with paid model (2 requests/second)

## Troubleshooting

**"API Error: 400 - OPENROUTER_API_KEY environment variable is not set"**
- Make sure you saved the `.env` file
- Restart the containers: `docker compose down` then `docker compose up --build`

**"API Error: 401 Unauthorized"**
- Your API key might be invalid
- Double-check you copied the entire key from OpenRouter
- Make sure there are no extra spaces in the `.env` file

**"No citations found"**
- The paper ID might be wrong
- Try both formats: `1706.03762` or `DOI:10.48550/arXiv.1706.03762`
- The paper might not be indexed in Semantic Scholar yet

## Stopping the Application

Press `Ctrl+C` in the terminal, then run:

```bash
docker compose down
```

## Next Steps

- Read the full [README.md](README.md) for more details
- Check API documentation at http://localhost:8000/docs
- Try analyzing your own research papers!

---

**Need Help?** Check the logs with `docker compose logs` to see detailed error messages.
