# 🚀 Quick Start - Testing Authentication System

## ⚡ 5-Minute Test

### 1. Start Everything

```bash
# Build and start all containers (PostgreSQL + API + Frontend)
docker compose up --build -d

# Watch logs to ensure everything starts correctly
docker compose logs -f
```

**Expected Output:**
```
db-1   | database system is ready to accept connections
api-1  | [DATABASE] Tables created successfully
api-1  | INFO:     Application startup complete
ui-1   | You can now view your Streamlit app in your browser
```

Press `Ctrl+C` to stop watching logs.

---

### 2. Register a User

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "password": "demo123",
    "full_name": "Demo User"
  }'
```

**Expected Response:**
```json
{
  "id": 1,
  "email": "demo@example.com",
  "is_active": true,
  "is_superuser": false,
  "is_verified": false,
  "full_name": "Demo User",
  "subscription_tier": "free",
  "created_at": "2025-01-20T10:30:00",
  "current_month_analyses": 0
}
```

---

### 3. Login and Get Token

```bash
# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demo@example.com&password=demo123"
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJhdWQiOlsiZmFzdGFwaS11c2VyczphdXRoIl0sImV4cCI6MTczNzQ2NjIwMH0...",
  "token_type": "bearer"
}
```

**Save the token:**
```bash
# Linux/Mac
export TOKEN="paste-your-token-here"

# Windows PowerShell
$env:TOKEN="paste-your-token-here"

# Windows CMD
set TOKEN=paste-your-token-here
```

---

### 4. Test the API with Authentication

```bash
# Check your usage stats
curl -X GET "http://localhost:8000/me/usage" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "current_month_analyses": 0,
  "limit": 10,
  "remaining": 10,
  "subscription_tier": "free",
  "reset_date": "2025-01-20T10:30:00"
}
```

```bash
# Analyze a paper
curl -X POST "http://localhost:8000/analyze" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paper_id": "1706.03762",
    "max_citations": 5
  }'
```

**Expected Response:**
```json
{
  "paper_id": "arXiv:1706.03762",
  "counts": {
    "support": 4,
    "refute": 0,
    "extend": 1,
    "neutral": 0
  },
  "items": [...],
  "consensus_score": 0.900,
  "analyzed_at": "2025-01-20T10:35:00"
}
```

```bash
# Check usage again (should have increased)
curl -X GET "http://localhost:8000/me/usage" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "current_month_analyses": 1,
  "limit": 10,
  "remaining": 9,
  "subscription_tier": "free"
}
```

---

### 5. View Analysis History

```bash
curl -X GET "http://localhost:8000/me/history" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
[
  {
    "id": 1,
    "paper_id": "arXiv:1706.03762",
    "created_at": "2025-01-20T10:35:00",
    "citations_analyzed": 5,
    "support_count": 4,
    "extend_count": 1,
    "neutral_count": 0,
    "refute_count": 0,
    "consensus_score": 0.900
  }
]
```

---

### 6. Test Usage Limits

```bash
# Run 10 more analyses to hit the free tier limit
for i in {2..11}; do
  echo "Analysis #$i"
  curl -X POST "http://localhost:8000/analyze" \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"paper_id": "1706.03762", "max_citations": 2}'
  echo ""
done
```

**Expected:** First 9 requests succeed, 10th request fails with:
```json
{
  "detail": {
    "message": "Monthly analysis limit reached",
    "current_usage": 10,
    "limit": 10,
    "subscription_tier": "free",
    "upgrade_info": "Upgrade to Pro ($29/month) for 100 analyses/month"
  }
}
```

---

## 🔍 Verify Database Records

```bash
# Connect to PostgreSQL
docker compose exec db psql -U gndtruth -d gndtruth

# Check users
SELECT id, email, subscription_tier, current_month_analyses FROM users;

# Check analyses
SELECT id, user_id, paper_id, consensus_score, created_at
FROM analyses
ORDER BY created_at DESC
LIMIT 5;

# Exit
\q
```

---

## 🌐 Test API Documentation

Open your browser:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

Try the "Authorize" button in Swagger UI:
1. Click the green "Authorize" button
2. Paste your token
3. Click "Authorize"
4. Now you can test all endpoints with the UI

---

## 🧹 Clean Up

```bash
# Stop containers
docker compose down

# Remove database volume (fresh start)
docker compose down -v

# Remove all containers and images
docker compose down --rmi all -v
```

---

## ❓ Troubleshooting

### Issue: "Unauthorized" Error

**Solution:** Your token may have expired or is invalid. Login again:
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=demo@example.com&password=demo123"
```

### Issue: Database Connection Error

**Solution:** Check database is running:
```bash
docker compose ps
docker compose logs db
```

### Issue: "Email already registered"

**Solution:** Either:
1. Use a different email
2. Login with existing account
3. Reset database: `docker compose down -v && docker compose up -d`

---

## 📚 Next Steps

- Read [AUTHENTICATION_GUIDE.md](AUTHENTICATION_GUIDE.md) for complete documentation
- Review [PHASE_1_IMPLEMENTATION_SUMMARY.md](PHASE_1_IMPLEMENTATION_SUMMARY.md) for technical details
- Check [PRODUCTION_ROADMAP.md](PRODUCTION_ROADMAP.md) for scaling plan

---

**Status:** ✅ Authentication system fully implemented and tested

**Cost Savings:** $40-500/month (migrated from Snowflake to PostgreSQL)

**Ready for:** Phase 2 (Stripe integration) or Frontend UI
