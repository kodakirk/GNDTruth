import os
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

from .models import AnalysisRequest, AnalysisResponse, AnalysisCounts, TTSRequest
from . import services
from .database import create_db_and_tables, get_async_session
from .db_models import User, Analysis
from .auth import auth_backend, fastapi_users, current_active_user, current_user_optional
from .user_schemas import UserRead, UserCreate, UsageStats, AnalysisHistory

# Load environment variables from .env file
load_dotenv()

# Monthly analysis limit per user (set high for a campus deployment).
# Override via MONTHLY_ANALYSIS_LIMIT env var.
MONTHLY_LIMIT = int(os.getenv("MONTHLY_ANALYSIS_LIMIT", "500"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for database initialization."""
    await create_db_and_tables()
    print("[DATABASE] Tables created successfully")
    yield


app = FastAPI(
    title="GNDTruth API",
    description="Analyze academic papers through citation network analysis",
    version="5.0.0",
    lifespan=lifespan
)

# CORS — allow the Streamlit frontend and Nginx proxy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Nginx sits in front; internal traffic is trusted
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Authentication routers ──────────────────────────────────────────────────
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


# ── Health check ────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return {
        "service": "GNDTruth API",
        "version": "5.0.0",
        "status": "operational",
        "model": os.getenv("OLLAMA_MODEL", "mistral"),
    }


# ── Usage stats ─────────────────────────────────────────────────────────────
@app.get("/me/usage", response_model=UsageStats)
async def get_usage_stats(
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Get current user's usage statistics."""
    remaining = max(0, MONTHLY_LIMIT - user.current_month_analyses)
    return UsageStats(
        current_month_analyses=user.current_month_analyses,
        limit=MONTHLY_LIMIT,
        remaining=remaining,
        subscription_tier=user.subscription_tier,
        reset_date=user.last_reset_date
    )


# ── Analysis history ─────────────────────────────────────────────────────────
@app.get("/me/history", response_model=list[AnalysisHistory])
async def get_analysis_history(
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
    limit: int = 50
):
    """Get current user's analysis history (most recent first)."""
    from sqlalchemy import select

    stmt = (
        select(Analysis)
        .where(Analysis.user_id == user.id)
        .order_by(Analysis.created_at.desc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    analyses = result.scalars().all()

    return [
        AnalysisHistory(
            id=a.id,
            paper_id=a.paper_id,
            paper_title=a.paper_title,
            created_at=a.created_at,
            citations_analyzed=a.citations_analyzed,
            support_count=a.support_count,
            extend_count=a.extend_count,
            neutral_count=a.neutral_count,
            refute_count=a.refute_count,
            consensus_score=a.consensus_score,
            processing_time_seconds=a.processing_time_seconds,
        )
        for a in analyses
    ]


# ── Text-to-speech (optional) ────────────────────────────────────────────────
@app.post("/tts")
async def text_to_speech(req: TTSRequest):
    """Convert text to speech using ElevenLabs API (optional feature)."""
    api_key = os.getenv("ELEVEN_LABS_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="ELEVEN_LABS_API_KEY is not configured on this server."
        )

    try:
        from elevenlabs.client import ElevenLabs
        from elevenlabs import VoiceSettings

        client = ElevenLabs(api_key=api_key)
        voice_settings = VoiceSettings(
            stability=0.71,
            similarity_boost=0.5,
            style=0.0,
            use_speaker_boost=True
        )
        audio_generator = client.text_to_speech.convert(
            text=req.text,
            voice_id=req.voice_id,
            model_id="eleven_turbo_v2_5",
            voice_settings=voice_settings
        )
        audio_bytes = b"".join(audio_generator)
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={"Content-Disposition": "attachment; filename=speech.mp3"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS error: {str(e)}")


# ── Core analysis endpoint ───────────────────────────────────────────────────
@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    req: AnalysisRequest,
    user: Optional[User] = Depends(current_user_optional),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Analyze a paper's citation network to determine scientific consensus.
    Authentication is optional — unauthenticated users are limited to 10 citations.
    """
    start_time = datetime.now(timezone.utc)

    # Enforce usage limit for authenticated users
    if user:
        if user.current_month_analyses >= MONTHLY_LIMIT:
            raise HTTPException(
                status_code=429,
                detail={
                    "message": "Monthly analysis limit reached",
                    "current_usage": user.current_month_analyses,
                    "limit": MONTHLY_LIMIT,
                }
            )
    else:
        # Unauthenticated: cap at 10 citations
        if req.max_citations > 10:
            req.max_citations = 10

    # Verify Ollama is reachable (fast pre-check avoids confusing downstream errors)
    ollama_host = os.getenv("OLLAMA_HOST", "http://ollama:11434")
    if not ollama_host:
        raise HTTPException(
            status_code=500,
            detail="OLLAMA_HOST is not configured."
        )

    # Resolve paper ID from title if needed
    paper_id = req.paper_id
    if not paper_id and req.paper_title:
        print(f"Searching for paper by title: '{req.paper_title}'")
        paper_id = await services.search_paper_by_title(req.paper_title)
        if not paper_id:
            raise HTTPException(
                status_code=404,
                detail=f"No paper found matching title: '{req.paper_title}'"
            )

    if not paper_id:
        raise HTTPException(
            status_code=400,
            detail="Either paper_id or paper_title must be provided."
        )

    # Fetch paper metadata
    paper_metadata = await services.get_paper_metadata(paper_id)
    paper_title = paper_metadata.get("title") if paper_metadata else None
    is_retracted = paper_metadata.get("is_retracted", False) if paper_metadata else False
    retraction_notice = paper_metadata.get("retraction_notice") if paper_metadata else None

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

    original_authors = paper_metadata.get("authors", []) if paper_metadata else []
    fetch_limit = req.max_citations * 2 if req.use_temporal_distribution else req.max_citations

    citations = await services.fetch_citations_live(
        paper_id,
        fetch_limit,
        depth=req.analyze_depth,
        follow_up_limit=req.follow_up_limit,
        original_authors=original_authors if req.apply_authorship_bias else None,
    )

    if req.use_temporal_distribution and citations and len(citations) > req.max_citations:
        citations = services.apply_temporal_distribution(citations, req.max_citations)

    if not citations:
        return AnalysisResponse(
            paper_id=paper_id,
            paper_title=paper_title,
            counts=AnalysisCounts(support=0, refute=0, extend=0, neutral=0),
            items=[],
            consensus_score=0.0,
            analyzed_at=datetime.now(timezone.utc).isoformat()
        )

    items = await services.classify_citations_live(citations)

    if req.category_filters:
        filtered = [i for i in items if i.polarity in req.category_filters]
        items = filtered if filtered else items

    counts = AnalysisCounts(
        support=sum(1 for i in items if i.polarity == "support"),
        refute=sum(1 for i in items if i.polarity == "refute"),
        extend=sum(1 for i in items if i.polarity == "extend"),
        neutral=sum(1 for i in items if i.polarity == "neutral"),
    )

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
        total = max(len(items), 1)
        consensus_score = (counts.support + 0.5 * counts.extend - counts.refute) / total

    trend_analysis = services.calculate_trend_analysis(items)

    end_time = datetime.now(timezone.utc)
    processing_seconds = (end_time - start_time).total_seconds()

    response = AnalysisResponse(
        paper_id=paper_id,
        paper_title=paper_title,
        counts=counts,
        items=items,
        consensus_score=round(consensus_score, 3),
        trend_analysis=trend_analysis,
        analyzed_at=end_time.isoformat(),
    )

    # Persist to database for authenticated users
    if user:
        analysis_record = Analysis(
            user_id=user.id,
            paper_id=paper_id,
            paper_title=paper_title,
            citations_analyzed=len(items),
            support_count=counts.support,
            extend_count=counts.extend,
            neutral_count=counts.neutral,
            refute_count=counts.refute,
            consensus_score=consensus_score,
            processing_time_seconds=processing_seconds,
        )
        session.add(analysis_record)
        user.current_month_analyses += 1
        await session.commit()

    return response
