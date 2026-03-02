# 🔐 Authentication System Guide

## Overview

GNDTruth now includes a complete user authentication and authorization system with:

- ✅ **User Registration & Login** - Email/password authentication with JWT tokens
- ✅ **Usage Tracking** - Automatic tracking of analyses per user
- ✅ **Subscription Tiers** - Free (10/month), Pro (100/month), Enterprise (unlimited)
- ✅ **Usage Limits** - Automatic enforcement based on subscription tier
- ✅ **Analysis History** - Complete record of all user analyses
- ✅ **PostgreSQL Database** - Production-ready database instead of Snowflake

---

## 🚀 Quick Start

### 1. Start the Services

```bash
# Start PostgreSQL + API + Frontend
docker compose up --build -d

# Check logs
docker compose logs -f
```

### 2. Register a New User

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123",
    "full_name": "John Doe"
  }'
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "is_superuser": false,
  "is_verified": false,
  "full_name": "John Doe",
  "subscription_tier": "free",
  "created_at": "2025-01-20T10:30:00",
  "current_month_analyses": 0,
  "last_reset_date": "2025-01-20T10:30:00"
}
```

### 3. Login to Get Access Token

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=securepassword123"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 4. Use the Token for Authenticated Requests

```bash
# Set your token
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# Analyze a paper
curl -X POST "http://localhost:8000/analyze" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paper_id": "1706.03762",
    "max_citations": 10
  }'
```

---

## 📊 API Endpoints

### Authentication Endpoints

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/auth/register` | POST | Register new user | No |
| `/auth/login` | POST | Login and get JWT token | No |
| `/auth/logout` | POST | Logout (invalidate token) | Yes |
| `/auth/forgot-password` | POST | Request password reset | No |
| `/auth/reset-password` | POST | Reset password with token | No |
| `/auth/request-verify-token` | POST | Request email verification | Yes |
| `/auth/verify` | POST | Verify email with token | No |

### User Management Endpoints

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/users/me` | GET | Get current user profile | Yes |
| `/users/me` | PATCH | Update current user profile | Yes |
| `/me/usage` | GET | Get usage statistics | Yes |
| `/me/history` | GET | Get analysis history | Yes |

### Analysis Endpoints

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/analyze` | POST | Analyze paper citations | Yes |
| `/tts` | POST | Convert text to speech | No |

---

## 💳 Subscription Tiers

### Free Tier
- **Cost:** $0/month
- **Limit:** 10 analyses/month
- **Features:**
  - Basic citation analysis
  - Access to all analysis types
  - ElevenLabs TTS
  - Solana verification

### Pro Tier
- **Cost:** $29/month
- **Limit:** 100 analyses/month
- **Features:**
  - Everything in Free
  - Priority support
  - Export to CSV/PDF
  - API access
  - Analysis history

### Enterprise Tier
- **Cost:** $299/month
- **Limit:** Unlimited analyses
- **Features:**
  - Everything in Pro
  - Dedicated support
  - Custom integrations
  - Team collaboration
  - Advanced analytics

---

## 📖 Usage Examples

### Check Your Usage Statistics

```bash
curl -X GET "http://localhost:8000/me/usage" \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
{
  "current_month_analyses": 3,
  "limit": 10,
  "remaining": 7,
  "subscription_tier": "free",
  "reset_date": "2025-01-01T00:00:00"
}
```

### Get Your Analysis History

```bash
curl -X GET "http://localhost:8000/me/history?limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

**Response:**
```json
[
  {
    "id": 123,
    "paper_id": "1706.03762",
    "created_at": "2025-01-20T14:30:00",
    "citations_analyzed": 20,
    "support_count": 15,
    "extend_count": 3,
    "neutral_count": 2,
    "refute_count": 0,
    "consensus_score": 0.825,
    "processing_time_seconds": 12.5
  }
]
```

### Handle Usage Limit Errors

When you exceed your monthly limit:

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"paper_id": "1706.03762", "max_citations": 10}'
```

**Response (429 Too Many Requests):**
```json
{
  "detail": {
    "message": "Monthly analysis limit reached",
    "current_usage": 10,
    "limit": 10,
    "subscription_tier": "free",
    "upgrade_info": "Upgrade to Pro ($29/month) for 100 analyses/month or Enterprise ($299/month) for unlimited"
  }
}
```

---

## 🗄️ Database Schema

### Users Table

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(320) UNIQUE NOT NULL,
    hashed_password VARCHAR(1024) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    is_verified BOOLEAN DEFAULT FALSE,
    full_name VARCHAR(255),
    subscription_tier VARCHAR(20) DEFAULT 'free',
    stripe_customer_id VARCHAR(255),
    stripe_subscription_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    current_month_analyses INTEGER DEFAULT 0,
    last_reset_date TIMESTAMP DEFAULT NOW()
);
```

### Analyses Table

```sql
CREATE TABLE analyses (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    paper_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    citations_analyzed INTEGER NOT NULL,
    support_count INTEGER DEFAULT 0,
    extend_count INTEGER DEFAULT 0,
    neutral_count INTEGER DEFAULT 0,
    refute_count INTEGER DEFAULT 0,
    consensus_score FLOAT NOT NULL,
    processing_time_seconds FLOAT
);
```

### API Keys Table (Future)

```sql
CREATE TABLE api_keys (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    key_hash VARCHAR(255) UNIQUE NOT NULL,
    key_prefix VARCHAR(10) NOT NULL,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    last_used_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    total_requests INTEGER DEFAULT 0
);
```

---

## 🔧 Configuration

### Environment Variables

Add these to your [.env](.env) file:

```bash
# Database Configuration
DATABASE_URL=postgresql+asyncpg://gndtruth:gndtruth_password@localhost:5432/gndtruth

# Authentication (IMPORTANT: Change in production!)
JWT_SECRET=your-secret-key-change-this-in-production-to-a-random-64-character-string
```

### Docker Compose

The [docker-compose.yml](docker-compose.yml) includes PostgreSQL:

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: gndtruth
      POSTGRES_PASSWORD: gndtruth_password
      POSTGRES_DB: gndtruth
    volumes:
      - postgres_data:/var/lib/postgresql/data
```

---

## 🧪 Testing the Authentication System

### 1. Register Multiple Users

```bash
# Free tier user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "free@example.com",
    "password": "password123",
    "full_name": "Free User"
  }'

# Pro tier user (requires manual database update for now)
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "pro@example.com",
    "password": "password123",
    "full_name": "Pro User"
  }'
```

### 2. Login and Get Tokens

```bash
# Login as free user
FREE_TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=free@example.com&password=password123" | jq -r '.access_token')

echo "Free user token: $FREE_TOKEN"
```

### 3. Test Usage Limits

```bash
# Run 11 analyses to exceed free tier limit
for i in {1..11}; do
  echo "Analysis #$i"
  curl -X POST "http://localhost:8000/analyze" \
    -H "Authorization: Bearer $FREE_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"paper_id": "1706.03762", "max_citations": 5}'
  echo ""
done
```

The 11th request should fail with a 429 error.

### 4. Verify Database Records

```bash
# Connect to PostgreSQL
docker compose exec db psql -U gndtruth -d gndtruth

# Check users
SELECT id, email, subscription_tier, current_month_analyses FROM users;

# Check analyses
SELECT user_id, paper_id, created_at, consensus_score FROM analyses ORDER BY created_at DESC LIMIT 10;

# Exit
\q
```

---

## 🚨 Common Issues & Solutions

### Issue 1: "Database connection failed"

**Cause:** PostgreSQL container not running or not healthy

**Solution:**
```bash
# Check container status
docker compose ps

# View logs
docker compose logs db

# Restart containers
docker compose down && docker compose up -d
```

### Issue 2: "JWT token expired"

**Cause:** Token lifetime is 7 days, after which you need to login again

**Solution:**
```bash
# Get a new token
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=your@email.com&password=yourpassword"
```

### Issue 3: "Email already registered"

**Cause:** User with that email already exists

**Solution:**
```bash
# Use a different email, or login with existing account
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=existing@email.com&password=yourpassword"
```

### Issue 4: "Monthly analysis limit reached"

**Cause:** User has exceeded their monthly limit

**Solution:**
- Wait until next month (usage resets automatically)
- Upgrade to Pro or Enterprise tier
- For testing, manually reset counter in database:
  ```sql
  UPDATE users SET current_month_analyses = 0 WHERE email = 'user@example.com';
  ```

---

## 🔐 Security Best Practices

### Production Deployment Checklist

- [ ] **Change JWT_SECRET** to a cryptographically secure random string
  ```bash
  # Generate secure secret
  python -c "import secrets; print(secrets.token_urlsafe(64))"
  ```

- [ ] **Use HTTPS** for all API requests (configure reverse proxy)

- [ ] **Enable email verification** (configure SMTP server)

- [ ] **Set strong password requirements** (modify UserManager class)

- [ ] **Enable rate limiting** (add FastAPI middleware)

- [ ] **Use environment-specific secrets** (different for dev/staging/prod)

- [ ] **Enable database backups** (PostgreSQL WAL archiving)

- [ ] **Add monitoring** (Sentry for errors, DataDog for metrics)

### Password Requirements

Current implementation accepts any password. For production, modify [backend/auth.py](backend/auth.py):

```python
class UserManager(IntegerIDMixin, BaseUserManager[User, int]):
    async def validate_password(
        self,
        password: str,
        user: Union[UserCreate, User],
    ) -> None:
        if len(password) < 8:
            raise InvalidPasswordException(
                reason="Password must be at least 8 characters"
            )
        if not any(char.isdigit() for char in password):
            raise InvalidPasswordException(
                reason="Password must contain at least one number"
            )
        # Add more requirements as needed
```

---

## 📈 Next Steps

### Immediate (Already Implemented)
- ✅ User registration and login
- ✅ JWT-based authentication
- ✅ Usage tracking and limits
- ✅ PostgreSQL database
- ✅ Analysis history

### Phase 2 (Next Priority)
- [ ] Stripe integration for payments
- [ ] Automatic subscription tier upgrades
- [ ] Email verification system
- [ ] Password reset via email
- [ ] Frontend login/signup UI

### Phase 3 (Future)
- [ ] API key generation for Pro/Enterprise users
- [ ] Team collaboration features
- [ ] Usage analytics dashboard
- [ ] Export functionality (CSV, PDF)
- [ ] Webhook notifications

---

## 🆘 Support

### View API Documentation

Once the API is running, visit:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Check Logs

```bash
# All services
docker compose logs -f

# Just API
docker compose logs -f api

# Just database
docker compose logs -f db
```

### Access Database Directly

```bash
# PostgreSQL CLI
docker compose exec db psql -U gndtruth -d gndtruth

# Common queries
SELECT * FROM users;
SELECT * FROM analyses WHERE user_id = 1;
SELECT email, current_month_analyses, subscription_tier FROM users;
```

---

**Status:** ✅ Authentication system fully implemented and ready for testing

**Cost Savings:** Migrated from Snowflake ($40+/month) to PostgreSQL (free)

**Next Step:** Update frontend with login/signup UI or integrate Stripe for payments
