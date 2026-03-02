# 🚀 GNDTruth Production Roadmap
## From Hackathon Demo to End-User Webapp

---

## Executive Summary

**Current State:** Hackathon demo with simulated features
**Target State:** Production SaaS platform for academic paper analysis
**Timeline:** 3-6 months for MVP, 12 months for full platform
**Estimated Cost:** $500-2000/month at scale

---

## 🎯 Phase 1: MVP Foundation (Weeks 1-4)

### Priority 1: User Authentication & Management

**What to Build:**
- User registration & login
- Email verification
- Password reset
- User profiles
- API key management (per user)

**Technology Stack:**
```python
# Option A: FastAPI + PostgreSQL
- FastAPI-Users (authentication)
- PostgreSQL (user database)
- JWT tokens
- Bcrypt (password hashing)

# Option B: Auth0 / Clerk (Managed Service)
- Faster implementation
- $25-100/month
- Built-in features
```

**Implementation:**
```python
# backend/auth.py
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import JWTAuthentication

# User model
class User(BaseModel):
    id: UUID
    email: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    subscription_tier: str  # free, pro, enterprise
```

**Database Schema:**
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    subscription_tier VARCHAR(50) DEFAULT 'free',
    credits_remaining INT DEFAULT 10,  -- Free tier: 10 analyses
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE analysis_history (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    paper_id VARCHAR(255),
    consensus_score FLOAT,
    citation_count INT,
    created_at TIMESTAMP DEFAULT NOW()
);
```

**Cost:** $0 (self-hosted) or $25-100/month (Auth0/Clerk)

---

### Priority 2: Replace Snowflake with PostgreSQL

**Why:**
- Snowflake is expensive at scale ($2-500/month)
- PostgreSQL is free and sufficient for most use cases
- Simpler deployment

**Migration Plan:**

1. **Add PostgreSQL to docker-compose.yml:**
```yaml
services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: gndtruth
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  postgres_data:
```

2. **Update backend dependencies:**
```txt
# requirements.txt
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
alembic==1.13.0  # Database migrations
```

3. **Replace Snowflake code:**
```python
# backend/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# Replace log_to_snowflake() with:
def log_to_postgres(data: AnalysisResponse, user_id: UUID):
    db = SessionLocal()
    try:
        analysis = Analysis(
            user_id=user_id,
            paper_id=data.paper_id,
            consensus_score=data.consensus_score,
            # ...
        )
        db.add(analysis)
        db.commit()
    finally:
        db.close()
```

**Cost Savings:** -$2-500/month

---

### Priority 3: Usage Limits & Monetization

**Free Tier:**
- 10 analyses/month
- Up to 10 citations per analysis
- No TTS
- No export features

**Pro Tier ($29/month):**
- 100 analyses/month
- Up to 50 citations per analysis
- TTS enabled
- Export to CSV/PDF
- API access

**Enterprise Tier ($299/month):**
- Unlimited analyses
- Up to 100 citations per analysis
- Priority processing
- Team collaboration
- Dedicated support
- Custom integrations

**Implementation:**
```python
# backend/middleware.py
async def check_usage_limits(user: User, request: AnalysisRequest):
    if user.subscription_tier == "free":
        if user.analyses_this_month >= 10:
            raise HTTPException(
                status_code=429,
                detail="Free tier limit reached. Upgrade to Pro for more analyses."
            )
        if request.max_citations > 10:
            raise HTTPException(
                status_code=400,
                detail="Free tier limited to 10 citations. Upgrade to Pro."
            )
```

**Payment Integration:**
```python
# Use Stripe for payments
import stripe

stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

@app.post("/create-checkout-session")
async def create_checkout_session(tier: str, user: User):
    session = stripe.checkout.Session.create(
        customer_email=user.email,
        payment_method_types=['card'],
        line_items=[{
            'price': PRICE_IDS[tier],  # Stripe price ID
            'quantity': 1,
        }],
        mode='subscription',
        success_url='https://gndtruth.com/success',
        cancel_url='https://gndtruth.com/cancel',
    )
    return {"sessionId": session.id}
```

**Revenue Projection:**
- 100 free users → $0
- 50 pro users @ $29 → $1,450/month
- 5 enterprise @ $299 → $1,495/month
- **Total:** ~$3,000/month revenue

**Costs:**
- Infrastructure: $200-500/month
- APIs: $500-1000/month
- **Net Profit:** $1,500-2,300/month

---

### Priority 4: Real Deployment (Not Docker Compose)

**Replace Vultr + Cloudflare with Modern Platform:**

**Option A: Railway (Recommended for MVP)**
```yaml
# railway.json
{
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "numReplicas": 2,
    "healthcheckPath": "/",
    "restartPolicyType": "ON_FAILURE"
  }
}
```

**Deployment:**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway init
railway up

# Add services
railway add postgres
railway add redis

# Set environment variables
railway variables set OPENROUTER_API_KEY=...
```

**Cost:** $5-20/month (hobby), $20-100/month (production)

**Option B: Render**
- Similar to Railway
- Free tier available
- $7/month for basic
- $25/month for production

**Option C: AWS (Enterprise)**
- EC2 + RDS + ElastiCache + CloudFront
- More complex, more control
- $100-500/month

**Recommendation:** Start with Railway, migrate to AWS when you hit 1000+ users.

---

## 🎯 Phase 2: Production Features (Weeks 5-8)

### Feature 1: User Dashboard

**What Users See:**
```
┌─────────────────────────────────────────┐
│  GNDTruth Dashboard                     │
├─────────────────────────────────────────┤
│  Welcome back, user@email.com!          │
│                                         │
│  Your Stats This Month:                 │
│  📊 Analyses: 7/10                      │
│  ⏱️  Time Saved: 3.5 hours              │
│  📈 Papers Analyzed: 7                  │
│                                         │
│  Recent Analyses:                       │
│  [Table with history]                   │
│                                         │
│  [Upgrade to Pro] [New Analysis]        │
└─────────────────────────────────────────┘
```

**Implementation:**
```python
# New Streamlit pages
pages/
  ├── 1_🏠_Dashboard.py
  ├── 2_📊_New_Analysis.py
  ├── 3_📚_History.py
  ├── 4_⚙️_Settings.py
  └── 5_💳_Billing.py
```

---

### Feature 2: Analysis History & Export

**Database:**
```sql
CREATE TABLE saved_analyses (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    paper_id VARCHAR(255),
    paper_title TEXT,
    consensus_score FLOAT,
    total_citations INT,
    support_count INT,
    refute_count INT,
    extend_count INT,
    neutral_count INT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE saved_citations (
    id UUID PRIMARY KEY,
    analysis_id UUID REFERENCES saved_analyses(id),
    citing_paper_id VARCHAR(255),
    polarity VARCHAR(50),
    confidence FLOAT,
    explanation TEXT
);
```

**Export Formats:**
```python
# backend/export.py
from fpdf import FPDF
import pandas as pd

@app.get("/export/{analysis_id}")
async def export_analysis(
    analysis_id: UUID,
    format: str,  # "csv", "pdf", "json"
    user: User
):
    analysis = get_analysis(analysis_id, user.id)

    if format == "csv":
        df = pd.DataFrame(analysis.citations)
        return df.to_csv()

    elif format == "pdf":
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt=f"Analysis: {analysis.paper_title}")
        # ... add content
        return pdf.output(dest='S').encode('latin-1')

    elif format == "json":
        return analysis.dict()
```

---

### Feature 3: API Access (Pro/Enterprise)

**REST API:**
```python
# Public API for Pro/Enterprise users
@app.post("/api/v1/analyze")
async def api_analyze(
    request: AnalysisRequest,
    api_key: str = Header(...)
):
    user = validate_api_key(api_key)
    check_rate_limit(user)

    result = await analyze_paper(request, user)
    return result

# Rate limiting
from slowapi import Limiter
limiter = Limiter(key_func=get_api_key)

@app.post("/api/v1/analyze")
@limiter.limit("100/hour")  # Pro tier
async def api_analyze(...):
    pass
```

**API Documentation:**
```python
# Auto-generated with FastAPI
@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")
```

**SDK (Optional):**
```python
# Python SDK for developers
import gndtruth

client = gndtruth.Client(api_key="your_key")
analysis = client.analyze(
    paper_id="1706.03762",
    max_citations=20
)

print(f"Consensus: {analysis.consensus_score}")
for citation in analysis.citations:
    print(f"- {citation.polarity}: {citation.title}")
```

---

### Feature 4: Real Solana Integration (Optional)

**Cost-Benefit Analysis:**
- **Cost:** ~$0.000005 per transaction
- **Benefit:** Immutable verification records, Web3 credibility
- **Decision:** Implement only if targeting Web3/crypto audience

**Implementation:**
```python
# backend/blockchain.py
from solana.rpc.api import Client
from solana.transaction import Transaction
from solana.system_program import TransferParams, transfer

solana_client = Client("https://api.devnet.solana.com")

async def verify_on_solana(classification: dict, user_wallet: str):
    # Create transaction
    tx = Transaction()

    # Add instruction to store data on-chain
    # (Requires custom Solana program deployed)

    # Sign and send
    signature = solana_client.send_transaction(tx, user_wallet)

    # Wait for confirmation
    confirmed = solana_client.confirm_transaction(signature)

    return {
        "signature": signature,
        "explorer_url": f"https://explorer.solana.com/tx/{signature}?cluster=devnet"
    }
```

**User Flow:**
1. User connects Phantom/Solflare wallet
2. Click "Verify on Solana"
3. Approve transaction in wallet
4. Transaction submitted to blockchain
5. Show real blockchain explorer link

**Recommendation:** Add this in Phase 3 after core features are stable.

---

## 🎯 Phase 3: Scale & Optimize (Weeks 9-16)

### Optimization 1: Caching Layer

**Add Redis:**
```yaml
# docker-compose.yml / railway.yaml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
```

**Implementation:**
```python
import redis
from functools import wraps

redis_client = redis.Redis(host='redis', port=6379)

def cache_result(ttl=3600):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{args}:{kwargs}"

            # Check cache
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)

            # Compute and cache
            result = await func(*args, **kwargs)
            redis_client.setex(
                cache_key,
                ttl,
                json.dumps(result)
            )
            return result
        return wrapper
    return decorator

@cache_result(ttl=86400)  # Cache for 24 hours
async def fetch_citations(paper_id: str):
    # Expensive API call
    return await semantic_scholar.get_citations(paper_id)
```

**Benefits:**
- 90% reduction in API calls
- Faster response times
- Lower costs

---

### Optimization 2: Background Job Queue

**Add Celery + Redis:**
```python
# backend/celery_app.py
from celery import Celery

celery_app = Celery(
    'gndtruth',
    broker='redis://redis:6379/0',
    backend='redis://redis:6379/1'
)

@celery_app.task
def analyze_paper_async(paper_id: str, user_id: UUID):
    # Long-running analysis
    result = analyze_paper(paper_id)

    # Save to database
    save_analysis(result, user_id)

    # Send email notification
    send_email(user_id, "Analysis Complete", result)

    return result

# In API endpoint:
@app.post("/analyze")
async def analyze(request: AnalysisRequest, user: User):
    # Queue the job
    task = analyze_paper_async.delay(
        request.paper_id,
        user.id
    )

    return {
        "status": "queued",
        "task_id": task.id,
        "message": "Analysis started. You'll receive an email when complete."
    }
```

**Benefits:**
- Non-blocking API
- Better user experience
- Can handle high load

---

### Optimization 3: CDN for Static Assets

**Cloudflare Configuration:**
```nginx
# Cache static assets
location /static/ {
    proxy_cache_valid 200 30d;
    proxy_cache_bypass $http_pragma;
    add_header Cache-Control "public, max-age=2592000";
}

# API requests (no cache)
location /api/ {
    proxy_pass http://backend:8000;
    add_header Cache-Control "no-cache";
}
```

**Benefits:**
- Faster page loads globally
- Reduced server load
- $0 (Cloudflare free tier)

---

### Optimization 4: Database Indexing

```sql
-- Improve query performance
CREATE INDEX idx_user_analyses ON analysis_history(user_id, created_at DESC);
CREATE INDEX idx_paper_id ON saved_analyses(paper_id);
CREATE INDEX idx_analysis_citations ON saved_citations(analysis_id);

-- Full-text search
CREATE INDEX idx_paper_title_search ON saved_analyses
USING gin(to_tsvector('english', paper_title));
```

---

## 🎯 Phase 4: Advanced Features (Months 4-6)

### Feature 1: Team Collaboration

```sql
CREATE TABLE teams (
    id UUID PRIMARY KEY,
    name VARCHAR(255),
    created_at TIMESTAMP
);

CREATE TABLE team_members (
    team_id UUID REFERENCES teams(id),
    user_id UUID REFERENCES users(id),
    role VARCHAR(50),  -- owner, admin, member
    joined_at TIMESTAMP,
    PRIMARY KEY (team_id, user_id)
);

CREATE TABLE team_analyses (
    analysis_id UUID REFERENCES saved_analyses(id),
    team_id UUID REFERENCES teams(id),
    shared_at TIMESTAMP
);
```

### Feature 2: Paper Collections

```sql
CREATE TABLE collections (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    name VARCHAR(255),
    description TEXT,
    is_public BOOLEAN DEFAULT FALSE
);

CREATE TABLE collection_papers (
    collection_id UUID REFERENCES collections(id),
    paper_id VARCHAR(255),
    added_at TIMESTAMP
);
```

### Feature 3: Alerts & Monitoring

```python
# Email when new citations are found
@celery_app.task
def check_new_citations():
    watched_papers = get_watched_papers()

    for paper in watched_papers:
        new_citations = get_new_citations_since(
            paper.id,
            paper.last_checked
        )

        if new_citations:
            send_email(
                paper.user_id,
                f"New citations for {paper.title}",
                f"Found {len(new_citations)} new citations"
            )
```

### Feature 4: AI Research Assistant

```python
# GPT-4 integration for insights
@app.post("/insights")
async def generate_insights(analysis_id: UUID, user: User):
    analysis = get_analysis(analysis_id)

    prompt = f"""
    Analyze this citation network:

    Paper: {analysis.paper_title}
    Consensus Score: {analysis.consensus_score}
    Support: {analysis.support_count}
    Refute: {analysis.refute_count}

    Provide 3-5 key insights about this paper's reception.
    """

    response = await openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )

    return {"insights": response.choices[0].message.content}
```

---

## 💰 Cost Breakdown at Scale

### 1000 Active Users (100 analyses/day)

**Infrastructure:**
- Railway/Render: $50-100/month
- PostgreSQL (managed): $25/month
- Redis: $10/month
- **Subtotal:** $85-135/month

**APIs:**
- OpenRouter (Gemini): ~$50/month
- Semantic Scholar: FREE
- ElevenLabs (Pro tier): ~$50/month
- **Subtotal:** $100/month

**Tools:**
- Stripe (2.9% + $0.30): ~$100/month
- Email (SendGrid): $20/month
- Monitoring (Sentry): $26/month
- **Subtotal:** $146/month

**Total Monthly Cost:** ~$431/month

**Revenue (Conservative):**
- 900 free users: $0
- 80 pro @ $29: $2,320
- 20 enterprise @ $299: $5,980
- **Total:** $8,300/month

**Net Profit:** ~$7,869/month ($94,428/year)

---

### 10,000 Active Users (1000 analyses/day)

**Infrastructure:** $300-500/month
**APIs:** $800-1200/month
**Tools:** $300/month
**Total Cost:** ~$1,600/month

**Revenue:**
- 8000 free: $0
- 1500 pro @ $29: $43,500
- 500 enterprise @ $299: $149,500
- **Total:** $193,000/month

**Net Profit:** ~$191,400/month ($2.3M/year)

---

## 🛠️ Technology Stack Summary

### Current (Hackathon)
```
Frontend: Streamlit
Backend: FastAPI
Database: Snowflake (expensive!)
Deployment: Docker Compose (single server)
Auth: None
Payment: None
```

### Production (Recommended)
```
Frontend: Streamlit or React
Backend: FastAPI + PostgreSQL
Cache: Redis
Queue: Celery
Database: PostgreSQL (users, analyses)
         TimescaleDB (analytics, optional)
Deployment: Railway → AWS (as you scale)
Auth: FastAPI-Users or Auth0
Payment: Stripe
Monitoring: Sentry + DataDog
CDN: Cloudflare
Email: SendGrid
```

---

## 📋 Implementation Checklist

### Week 1-2: Foundation
- [ ] Add PostgreSQL to replace Snowflake
- [ ] Implement user authentication
- [ ] Create user database schema
- [ ] Add usage tracking

### Week 3-4: Monetization
- [ ] Integrate Stripe payments
- [ ] Implement tier-based limits
- [ ] Create pricing page
- [ ] Add subscription management

### Week 5-6: User Experience
- [ ] Build user dashboard
- [ ] Add analysis history
- [ ] Implement export (CSV/PDF)
- [ ] Create settings page

### Week 7-8: Production Deploy
- [ ] Deploy to Railway/Render
- [ ] Set up domain + SSL
- [ ] Configure environment variables
- [ ] Test in production

### Week 9-12: Optimization
- [ ] Add Redis caching
- [ ] Implement Celery jobs
- [ ] Set up monitoring
- [ ] Performance testing

### Week 13-16: Growth
- [ ] Add API access
- [ ] Team features
- [ ] Collections
- [ ] AI insights

---

## 🎯 Success Metrics

**Month 1:**
- 100 signups
- 10 paying customers
- $290 MRR

**Month 3:**
- 500 signups
- 50 paying customers
- $1,450 MRR

**Month 6:**
- 2000 signups
- 200 paying customers
- $5,800 MRR

**Month 12:**
- 10,000 signups
- 1000 paying customers
- $29,000 MRR

---

## 🚀 Next Steps

1. **This Week:**
   - Review this roadmap
   - Decide on target market (researchers, students, institutions?)
   - Choose deployment platform

2. **Next Week:**
   - Start Phase 1, Priority 1 (User Auth)
   - Set up PostgreSQL locally
   - Create user registration flow

3. **By End of Month:**
   - Complete Phase 1 (MVP Foundation)
   - Deploy to staging environment
   - Start beta testing with 10-20 users

---

**Want me to start implementing any of these phases?** I can begin with:
1. User authentication system
2. PostgreSQL migration
3. Stripe integration
4. Railway deployment

Let me know which you'd like to tackle first!
