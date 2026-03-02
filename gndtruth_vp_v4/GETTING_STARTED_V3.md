# 🚀 Getting Started with GNDTruth v3.0.0

**Production-Ready SaaS Platform**

---

## ⚡ Quick Start (5 Minutes)

### Step 1: Activate the New Frontend

```bash
# Navigate to project directory
cd c:\Users\DAS_ADMIN\gndtruth_vp_v4

# Backup old frontend
cd frontend
copy app.py app_v1_backup.py

# Activate new frontend
copy app_v2.py app.py

# Return to project root
cd ..
```

---

### Step 2: Start the Application

```bash
# Build and start all containers
docker compose up --build -d

# Watch logs to ensure everything starts
docker compose logs -f
```

**Expected output:**
```
db-1   | database system is ready to accept connections
api-1  | [DATABASE] Tables created successfully
api-1  | INFO:     Application startup complete
ui-1   | You can now view your Streamlit app in your browser
```

Press `Ctrl+C` to stop watching logs.

---

### Step 3: Access the Application

**Open your browser:**
```
http://localhost:8501
```

**You should see:**
- Modern gradient header
- Login/Signup buttons in sidebar
- Prompts to login before analyzing

---

### Step 4: Create Your First Account

1. **Click "Sign Up" in sidebar**

2. **Fill the form:**
   - Full Name: Your Name
   - Email: your@email.com
   - Password: yourpassword
   - Confirm Password: yourpassword

3. **Click "Create Account"**

4. **You'll be redirected to Login page**

---

### Step 5: Login

1. **Enter your credentials:**
   - Email: your@email.com
   - Password: yourpassword

2. **Click "Login"**

3. **You're in!** You should now see:
   - Your name in sidebar
   - "FREE" tier badge
   - Usage stats: 0/10
   - Home page ready to analyze papers

---

### Step 6: Analyze Your First Paper

1. **Enter a paper ID:**
   ```
   1706.03762
   ```
   (This is the famous "Attention is All You Need" Transformer paper)

2. **Click "Analyze Paper"**

3. **Wait ~10-15 seconds** for analysis to complete

4. **View results:**
   - Consensus dashboard with metrics
   - Citation evidence
   - Can listen to citations with TTS
   - Can verify on Solana blockchain

5. **Check sidebar:**
   - Usage now shows: 1/10
   - Progress bar at 10%

---

### Step 7: Explore Other Features

**Analysis History:**
1. Click "Analysis History" in sidebar
2. See your past analysis listed

**Pricing Page:**
1. Click "Pricing & Upgrade" in sidebar
2. View all tiers (Free/Pro/Enterprise)
3. See upgrade options

---

## 🔧 Optional: Set Up Stripe (For Payments)

**Note:** This is only needed if you want to test upgrade functionality.

### 1. Create Stripe Account

```
Visit: https://dashboard.stripe.com/register
```

### 2. Get API Keys

```
Visit: https://dashboard.stripe.com/test/apikeys

Copy:
- Secret Key (sk_test_...)
- Publishable Key (pk_test_...)
```

### 3. Create Products

**Visit:** https://dashboard.stripe.com/test/products

**Product 1: GNDTruth Pro**
```
Name: GNDTruth Pro
Price: $29
Billing: Monthly recurring
```
→ Copy Price ID (price_...)

**Product 2: GNDTruth Enterprise**
```
Name: GNDTruth Enterprise
Price: $299
Billing: Monthly recurring
```
→ Copy Price ID (price_...)

### 4. Update `.env` File

Edit `c:\Users\DAS_ADMIN\gndtruth_vp_v4\.env`:

```bash
# Replace these lines:
STRIPE_SECRET_KEY=sk_test_YOUR_KEY_HERE
STRIPE_PUBLISHABLE_KEY=pk_test_YOUR_KEY_HERE
STRIPE_PRO_PRICE_ID=price_YOUR_PRO_PRICE_ID_HERE
STRIPE_ENTERPRISE_PRICE_ID=price_YOUR_ENTERPRISE_PRICE_ID_HERE
```

### 5. Restart Containers

```bash
docker compose down
docker compose up -d
```

### 6. Test Upgrade

**In the app:**
1. Go to Pricing page
2. Click "Upgrade to Pro"
3. Stripe Checkout opens
4. Use test card: `4242 4242 4242 4242`
5. Any future expiry date
6. Any 3-digit CVC
7. Click "Subscribe"
8. You'll be redirected back
9. Check sidebar - should now show "PRO" badge
10. Usage limit now: 0/100

---

## 📊 Features Overview

### ✅ Authentication
- Secure login/signup
- JWT token-based
- Session persistence
- Logout functionality

### ✅ Usage Tracking
- Real-time counter in sidebar
- Visual progress bar
- Limit enforcement
- Warnings when close to limit

### ✅ Subscription Tiers
- **Free:** 10 analyses/month
- **Pro:** 100 analyses/month ($29/mo)
- **Enterprise:** Unlimited ($299/mo)

### ✅ Pages
- **Home:** Paper analysis
- **History:** Past analyses
- **Pricing:** Upgrade options
- **Login/Signup:** Authentication

### ✅ Modern UI
- Gradient headers
- Card layouts
- Hover effects
- Progress bars
- Tier badges
- Clean design

---

## 🎯 Common Tasks

### Task 1: Analyze a Paper

```
1. Login to your account
2. Go to Home page
3. Enter paper ID (e.g., 1706.03762)
4. Adjust citation count (5-50)
5. Click "Analyze Paper"
6. Wait for results
7. View consensus dashboard
```

### Task 2: View Your History

```
1. Login to your account
2. Click "Analysis History" in sidebar
3. See all past analyses
4. Expand any item for details
```

### Task 3: Check Usage

```
1. Login to your account
2. Look at sidebar
3. See "Usage This Month" section
4. Shows current/limit/remaining
```

### Task 4: Upgrade Subscription

```
1. Login to your account
2. Click "Pricing & Upgrade" in sidebar
3. Choose Pro or Enterprise
4. Click "Upgrade" button
5. Complete Stripe checkout
6. Return to app
7. See upgraded tier in sidebar
```

### Task 5: Manage Subscription

```
1. Login as Pro/Enterprise user
2. Go to Pricing page
3. Click "Manage via Stripe Portal"
4. Opens Stripe Customer Portal
5. Update payment method
6. View invoices
7. Cancel subscription
```

---

## 🐛 Troubleshooting

### Issue: Can't Login

**Check:**
- Did you create an account first?
- Is the email correct?
- Is the password correct?
- Try resetting (signup again with different email)

### Issue: "Connection Error"

**Check:**
- Are containers running? `docker compose ps`
- Is API healthy? Visit http://localhost:8000
- Check logs: `docker compose logs api`

### Issue: Can't Analyze Papers

**Check:**
- Are you logged in?
- Have you hit your usage limit?
- Check sidebar for remaining analyses
- Try upgrading to higher tier

### Issue: Stripe Checkout Doesn't Work

**Check:**
- Did you set up Stripe account?
- Are STRIPE_SECRET_KEY and price IDs in `.env`?
- Did you restart containers after updating `.env`?
- Are you using test card number: 4242 4242 4242 4242?

### Issue: Database Connection Error

**Fix:**
```bash
docker compose down -v  # Remove volumes
docker compose up -d    # Fresh start
```

---

## 📞 Need Help?

### Documentation:
- **[PHASE_2_COMPLETE.md](PHASE_2_COMPLETE.md)** - Full implementation details
- **[AUTHENTICATION_GUIDE.md](AUTHENTICATION_GUIDE.md)** - Auth system guide
- **[PRODUCTION_ROADMAP.md](PRODUCTION_ROADMAP.md)** - Scaling plan

### API Docs:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Check Logs:
```bash
# All services
docker compose logs -f

# Just API
docker compose logs -f api

# Just frontend
docker compose logs -f ui

# Just database
docker compose logs -f db
```

### Database Access:
```bash
# Connect to PostgreSQL
docker compose exec db psql -U gndtruth -d gndtruth

# Check users
SELECT email, subscription_tier, current_month_analyses FROM users;

# Check analyses
SELECT paper_id, created_at, consensus_score FROM analyses ORDER BY created_at DESC LIMIT 10;

# Exit
\q
```

---

## 🎉 You're All Set!

**What You Have:**
- ✅ Full authentication system
- ✅ Usage tracking & limits
- ✅ Beautiful modern UI
- ✅ Multi-page navigation
- ✅ Analysis history
- ✅ Stripe integration (optional)
- ✅ Subscription management

**Next Steps:**
1. Analyze some papers
2. Explore all features
3. Test upgrade flow (with Stripe)
4. Deploy to production
5. Share with users!

---

**Questions?** Check the documentation or explore the app! 🚀

**Ready for Production?** See [PHASE_2_COMPLETE.md](PHASE_2_COMPLETE.md) for deployment guide.
