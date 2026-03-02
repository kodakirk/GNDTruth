import os
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
from elevenlabs.client import ElevenLabs
from elevenlabs import VoiceSettings
import snowflake.connector
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

from .models import AnalysisRequest, AnalysisResponse, AnalysisCounts, TTSRequest
from . import services
from .database import create_db_and_tables, get_async_session
from .db_models import User, Analysis, SubscriptionTier
from .auth import auth_backend, fastapi_users, current_active_user, current_user_optional
from .user_schemas import UserRead, UserCreate, UsageStats, AnalysisHistory
from . import stripe_routes

# Load environment variables from .env file
load_dotenv()

def log_to_snowflake(data: AnalysisResponse):
    """Log analysis results to Snowflake for long-term tracking and analytics."""
    try:
        # Get Snowflake credentials from environment
        snow_account = os.getenv("SNOWFLAKE_ACCOUNT")
        snow_user = os.getenv("SNOWFLAKE_USER")
        snow_password = os.getenv("SNOWFLAKE_PASSWORD")
        snow_database = os.getenv("SNOWFLAKE_DATABASE", "GNDTRUTH")
        snow_schema = os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC")
        snow_warehouse = os.getenv("SNOWFLAKE_WAREHOUSE", "COMPUTE_WH")

        if not all([snow_account, snow_user, snow_password]):
            print("Snowflake credentials not configured - skipping data logging", flush=True)
            return

        print(f"[SNOWFLAKE] Attempting to connect to account: {snow_account}", flush=True)

        # Connect to Snowflake
        conn = snowflake.connector.connect(
            account=snow_account,
            user=snow_user,
            password=snow_password,
            database=snow_database,
            schema=snow_schema,
            warehouse=snow_warehouse
        )

        print("[SNOWFLAKE] Connected successfully", flush=True)
        
        # Create cursor
        cur = conn.cursor()
        
        # Create table if it doesn't exist
        cur.execute("""
        CREATE TABLE IF NOT EXISTS paper_analysis (
            paper_id STRING,
            analyzed_at TIMESTAMP_NTZ,
            consensus_score FLOAT,
            support_count INT,
            refute_count INT,
            extend_count INT,
            neutral_count INT,
            total_citations INT
        )
        """)
        
        # Insert analysis results
        cur.execute("""
        INSERT INTO paper_analysis (
            paper_id,
            analyzed_at,
            consensus_score,
            support_count,
            refute_count,
            extend_count,
            neutral_count,
            total_citations
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s
        )
        """, (
            data.paper_id,
            datetime.now(timezone.utc),
            data.consensus_score,
            data.counts.support,
            data.counts.refute,
            data.counts.extend,
            data.counts.neutral,
            len(data.items)
        ))
        
        # Create citation details table if needed
        cur.execute("""
        CREATE TABLE IF NOT EXISTS citation_details (
            paper_id STRING,
            citing_paper_id STRING,
            polarity STRING,
            confidence FLOAT,
            analyzed_at TIMESTAMP_NTZ
        )
        """)
        
        # Insert citation details
        for item in data.items:
            cur.execute("""
            INSERT INTO citation_details (
                paper_id,
                citing_paper_id,
                polarity,
                confidence,
                analyzed_at
            ) VALUES (
                %s, %s, %s, %s, %s
            )
            """, (
                data.paper_id,
                item.citing_paper_id,
                item.polarity,
                item.confidence,
                datetime.now(timezone.utc)
            ))
        
        # Commit changes
        conn.commit()
        print(f"[SNOWFLAKE] Successfully logged analysis for paper {data.paper_id} to Snowflake", flush=True)

    except Exception as e:
        print(f"[SNOWFLAKE] Error logging to Snowflake: {str(e)}", flush=True)
        
    finally:
        if 'conn' in locals():
            conn.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for database initialization."""
    # Startup: Create database tables
    await create_db_and_tables()
    print("[DATABASE] Tables created successfully")
    yield
    # Shutdown: cleanup if needed


app = FastAPI(
    title="GNDTruth API (Production)",
    description="Analyze academic papers through citation network analysis with authentication",
    version="2.0.0",
    lifespan=lifespan
)

# Add CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],  # Streamlit frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include authentication routers
app.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix="/auth",
    tags=["auth"],
)
app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix="/auth",
    tags=["auth"],
)
app.include_router(
    fastapi_users.get_reset_password_router(),
    prefix="/auth",
    tags=["auth"],
)
app.include_router(
    fastapi_users.get_verify_router(UserRead),
    prefix="/auth",
    tags=["auth"],
)
app.include_router(
    fastapi_users.get_users_router(UserRead, UserCreate),
    prefix="/users",
    tags=["users"],
)

# Include Stripe payment routes
app.include_router(stripe_routes.router)

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "service": "GNDTruth API",
        "version": "2.0.0",
        "status": "operational",
        "auth_enabled": True
    }


@app.get("/me/usage", response_model=UsageStats)
async def get_usage_stats(
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Get current user's usage statistics."""
    # Define usage limits based on subscription tier
    limits = {
        SubscriptionTier.FREE: 10,
        SubscriptionTier.PRO: 100,
        SubscriptionTier.ENTERPRISE: 999999  # Effectively unlimited
    }

    limit = limits.get(user.subscription_tier, 10)
    remaining = max(0, limit - user.current_month_analyses)

    return UsageStats(
        current_month_analyses=user.current_month_analyses,
        limit=limit,
        remaining=remaining,
        subscription_tier=user.subscription_tier,
        reset_date=user.last_reset_date
    )


@app.get("/me/history", response_model=list[AnalysisHistory])
async def get_analysis_history(
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
    limit: int = 50
):
    """Get current user's analysis history."""
    from sqlalchemy import select

    # Query user's analyses, ordered by most recent
    stmt = select(Analysis).where(
        Analysis.user_id == user.id
    ).order_by(Analysis.created_at.desc()).limit(limit)

    result = await session.execute(stmt)
    analyses = result.scalars().all()

    return [
        AnalysisHistory(
            id=a.id,
            paper_id=a.paper_id,
            created_at=a.created_at,
            citations_analyzed=a.citations_analyzed,
            support_count=a.support_count,
            extend_count=a.extend_count,
            neutral_count=a.neutral_count,
            refute_count=a.refute_count,
            consensus_score=a.consensus_score,
            processing_time_seconds=a.processing_time_seconds
        )
        for a in analyses
    ]

@app.post("/tts")
async def text_to_speech(req: TTSRequest):
    """Convert text to speech using ElevenLabs API.

    Requires ELEVEN_LABS_API_KEY environment variable to be set.
    """
    api_key = os.getenv("ELEVEN_LABS_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="ELEVEN_LABS_API_KEY environment variable is not set"
        )

    try:
        # Initialize ElevenLabs client
        client = ElevenLabs(api_key=api_key)

        # Use better settings for citation reading
        voice_settings = VoiceSettings(
            stability=0.71,  # Slightly more stable than default
            similarity_boost=0.5,  # Default value
            style=0.0,      # Neutral style
            use_speaker_boost=True  # Better clarity
        )

        # Generate audio using the new SDK
        # Using eleven_turbo_v2_5 (latest model, available on free tier)
        audio_generator = client.text_to_speech.convert(
            text=req.text,
            voice_id=req.voice_id,
            model_id="eleven_turbo_v2_5",
            voice_settings=voice_settings
        )

        # Collect audio bytes from generator
        audio_bytes = b"".join(audio_generator)

        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=speech.mp3"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"ElevenLabs API error: {str(e)}"
        )

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    req: AnalysisRequest,
    background_tasks: BackgroundTasks,
    user: Optional[User] = Depends(current_user_optional),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Analyze a paper's citation network to determine scientific consensus.
    Authentication is optional - limited to 10 citations for unauthenticated users.

    - **paper_id**: DOI or arXiv ID (e.g., "10.1234/example" or "1706.03762")
    - **paper_title**: Alternative to paper_id - search by title
    - **max_citations**: Maximum number of citations to analyze (10-50)
    - **category_filters**: Filter results by categories
    - **use_temporal_weighting**: Weight newer papers more heavily
    - **use_temporal_distribution**: Distribute samples evenly across decades
    """
    # Check usage limits
    if user:
        # Authenticated user - check tier limits
        limits = {
            SubscriptionTier.FREE: 10,
            SubscriptionTier.PRO: 100,
            SubscriptionTier.ENTERPRISE: 999999
        }

        limit = limits.get(user.subscription_tier, 10)
        if user.current_month_analyses >= limit:
            raise HTTPException(
                status_code=429,
                detail={
                    "message": "Monthly analysis limit reached",
                    "current_usage": user.current_month_analyses,
                    "limit": limit,
                    "subscription_tier": user.subscription_tier.value,
                    "upgrade_info": "Upgrade to Pro ($29/month) for 100 analyses/month or Enterprise ($299/month) for unlimited"
                }
            )
    else:
        # Unauthenticated user - limit to 10 citations max
        if req.max_citations > 10:
            req.max_citations = 10

    # Validate API key
    if not os.getenv("OPENROUTER_API_KEY", "").strip():
        raise HTTPException(
            status_code=400,
            detail="OPENROUTER_API_KEY environment variable is not set. Please configure your API key."
        )

    # Handle title-based search
    paper_id = req.paper_id
    if not paper_id and req.paper_title:
        print(f"Searching for paper by title: '{req.paper_title}'")
        paper_id = await services.search_paper_by_title(req.paper_title)
        if not paper_id:
            raise HTTPException(
                status_code=404,
                detail=f"No paper found with title: '{req.paper_title}'"
            )

    if not paper_id:
        raise HTTPException(
            status_code=400,
            detail="Either paper_id or paper_title must be provided"
        )

    # Fetch paper metadata to get the title and check for retraction
    paper_metadata = await services.get_paper_metadata(paper_id)
    paper_title = paper_metadata.get("title") if paper_metadata else None
    is_retracted = paper_metadata.get("is_retracted", False) if paper_metadata else False
    retraction_notice = paper_metadata.get("retraction_notice") if paper_metadata else None

    # If paper is retracted, return immediately without further analysis
    if is_retracted:
        return AnalysisResponse(
            paper_id=paper_id,
            paper_title=paper_title,
            is_retracted=True,
            retraction_notice=retraction_notice,
            counts=AnalysisCounts(support=0, refute=0, extend=0, neutral=0),
            items=[],
            consensus_score=0.0,
            analyzed_at=datetime.now(timezone.utc).isoformat()
        )

    # Extract original authors for self-citation detection
    original_authors = paper_metadata.get("authors", []) if paper_metadata else []

    # Fetch citations from Semantic Scholar
    # Fetch more than needed if using temporal distribution
    fetch_limit = req.max_citations * 2 if req.use_temporal_distribution else req.max_citations

    citations = await services.fetch_citations_live(
        paper_id,
        fetch_limit,
        depth=req.analyze_depth,
        follow_up_limit=req.follow_up_limit,
        original_authors=original_authors if req.apply_authorship_bias else None,
    )

    # Apply temporal distribution if requested
    if req.use_temporal_distribution and citations and len(citations) > req.max_citations:
        citations = services.apply_temporal_distribution(citations, req.max_citations)

    # If no citations are found, return an empty but valid response
    if not citations:
        return AnalysisResponse(
            paper_id=paper_id,
            paper_title=paper_title,
            counts=AnalysisCounts(support=0, refute=0, extend=0, neutral=0),
            items=[],
            consensus_score=0.0,
            analyzed_at=datetime.now(timezone.utc).isoformat()
        )

    # Classify citations using LLM. Pass along any secondary evidence included in the fetched citations.
    items = await services.classify_citations_live(citations)

    # Apply category filters if specified
    if req.category_filters:
        filtered_items = [i for i in items if i.polarity in req.category_filters]
        items = filtered_items if filtered_items else items  # Don't return empty if all filtered

    # Calculate counts
    counts = AnalysisCounts(
        support=sum(1 for i in items if i.polarity == "support"),
        refute=sum(1 for i in items if i.polarity == "refute"),
        extend=sum(1 for i in items if i.polarity == "extend"),
        neutral=sum(1 for i in items if i.polarity == "neutral"),
    )

    # Calculate consensus score with multiple weighting factors
    if req.use_temporal_weighting or req.apply_authorship_bias or req.use_journal_metrics:
        consensus_score = services.calculate_weighted_consensus(
            items,
            lambda_decay=req.temporal_lambda if req.use_temporal_weighting else 0.0,
            favor_newer=req.favor_newer,
            apply_authorship_bias=req.apply_authorship_bias,
            authorship_penalty=req.authorship_penalty,
            use_journal_metrics=req.use_journal_metrics,
            journal_metrics=req.journal_metrics,
            invert_metrics=req.invert_metrics
        )
    else:
        # Traditional consensus score (no weighting)
        total = max(len(items), 1)
        consensus_score = (counts.support + 0.5 * counts.extend - counts.refute) / total

    # Calculate trend analysis
    trend_analysis = services.calculate_trend_analysis(items)

    # Create response object
    response = AnalysisResponse(
        paper_id=paper_id,
        paper_title=paper_title,
        counts=counts,
        items=items,
        consensus_score=round(consensus_score, 3),
        trend_analysis=trend_analysis,
        analyzed_at=datetime.now(timezone.utc).isoformat(),
    )

    # Save analysis to database and update usage (only for authenticated users)
    if user:
        analysis_record = Analysis(
            user_id=user.id,
            paper_id=paper_id,
            citations_analyzed=len(items),
            support_count=counts.support,
            extend_count=counts.extend,
            neutral_count=counts.neutral,
            refute_count=counts.refute,
            consensus_score=consensus_score,
            processing_time_seconds=None  # Could track this if needed
        )
        session.add(analysis_record)

        # Increment user's usage counter
        user.current_month_analyses += 1
        await session.commit()
        await session.refresh(user)

    # Add Snowflake logging as a background task
    background_tasks.add_task(log_to_snowflake, response)

    return response
