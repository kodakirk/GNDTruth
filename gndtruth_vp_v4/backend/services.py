import os
import json
import asyncio
import httpx
import time
from typing import List, Dict, Optional
from datetime import datetime
import random
from .models import CitationItem

# --- Helper Functions for Advanced Features ---

async def search_paper_by_title(title: str) -> Optional[str]:
    """
    Search for a paper by title and return its paper ID.
    Uses fuzzy matching and multiple fallback strategies for robustness.
    """
    from difflib import SequenceMatcher
    import urllib.parse

    S2_BASE_URL = "https://api.semanticscholar.org/graph/v1"

    headers = {}
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if api_key:
        headers["x-api-key"] = api_key

    # Helper function to calculate similarity
    def similarity(a: str, b: str) -> float:
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()

    async def try_search(query: str, limit: int = 5) -> Optional[str]:
        """Try searching with a specific query."""
        encoded_query = urllib.parse.quote(query)
        search_url = f"{S2_BASE_URL}/paper/search?query={encoded_query}&limit={limit}&fields=paperId,title,year"

        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(search_url, headers=headers, timeout=15)
                response.raise_for_status()
                data = response.json()

                if data.get("data") and len(data["data"]) > 0:
                    # Find best match using fuzzy matching
                    best_match = None
                    best_score = 0.0

                    for paper in data["data"]:
                        paper_title = paper.get("title", "")
                        score = similarity(query, paper_title)

                        if score > best_score:
                            best_score = score
                            best_match = paper

                    # Accept if similarity > 0.6 (60% match)
                    if best_match and best_score > 0.6:
                        paper_id = best_match.get("paperId")
                        found_title = best_match.get("title", "")
                        print(f"Found paper: '{found_title}' (similarity: {best_score:.2f}) with ID: {paper_id}")
                        return paper_id

                return None
        except Exception as e:
            print(f"Search attempt failed for '{query}': {str(e)}")
            return None

    # Strategy 1: Try exact title
    result = await try_search(title)
    if result:
        return result

    # Strategy 2: Try without special characters
    simplified_title = ''.join(c for c in title if c.isalnum() or c.isspace())
    if simplified_title != title:
        print(f"Retrying with simplified title: '{simplified_title}'")
        result = await try_search(simplified_title)
        if result:
            return result

    # Strategy 3: Try first significant words (remove common words)
    stop_words = {'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with'}
    words = [w for w in title.split() if w.lower() not in stop_words]
    if len(words) >= 3:
        key_words = ' '.join(words[:10])  # First 10 significant words
        print(f"Retrying with key words: '{key_words}'")
        result = await try_search(key_words)
        if result:
            return result

    print(f"No papers found for title: '{title}' after multiple search strategies")
    return None


async def get_paper_metadata(paper_id: str) -> Optional[Dict]:
    """Fetch paper metadata (title, year, retraction status, etc.) from Semantic Scholar."""
    S2_BASE_URL = "https://api.semanticscholar.org/graph/v1"
    # Request additional fields to detect retraction
    paper_url = f"{S2_BASE_URL}/paper/{paper_id}?fields=paperId,title,year,authors,externalIds,publicationTypes"

    headers = {}
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if api_key:
        headers["x-api-key"] = api_key

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(paper_url, headers=headers, timeout=10)
            response.raise_for_status()
            metadata = response.json()

            # Check for retraction indicators
            is_retracted = False
            retraction_notice = None

            # Check publication types for retraction
            pub_types = metadata.get("publicationTypes", [])
            if pub_types and any("Retract" in str(pt) for pt in pub_types):
                is_retracted = True
                retraction_notice = "This paper has been retracted."

            # Check title for retraction keywords
            title = metadata.get("title", "").lower()
            if any(keyword in title for keyword in ["retracted", "retraction of", "retraction notice"]):
                is_retracted = True
                if not retraction_notice:
                    retraction_notice = "This paper appears to be a retraction notice or has been retracted."

            # Add retraction info to metadata
            metadata["is_retracted"] = is_retracted
            metadata["retraction_notice"] = retraction_notice

            return metadata
    except Exception as e:
        print(f"Error fetching paper metadata: {str(e)}")
        return None


def get_journal_metrics(journal_name: str, metrics: List[str]) -> Optional[dict]:
    """
    Lookup journal quality metrics for a given journal name.

    This is a stub implementation. In production, this would:
    - Query journal metrics databases (e.g., JCR, Scopus, etc.)
    - Use APIs for Eigenfactor Score, SJR, SNIP
    - Cache results for performance

    Args:
        journal_name: Name of the journal/venue
        metrics: List of metrics to retrieve (e.g., ["eigenfactor", "sjr", "snip"])

    Returns:
        Dictionary with metric scores, or None if not found
    """
    if not journal_name:
        return None

    # Stub: In production, implement real journal metrics lookup
    # For now, return None to indicate metrics not available
    # Real implementation would query databases like:
    # - Eigenfactor Project API
    # - SCImago Journal Rank (SJR) API
    # - Scopus metrics

    # Example structure that would be returned:
    # return {
    #     "eigenfactor": 0.012345,  # Higher is better
    #     "sjr": 1.234,             # Higher is better
    #     "snip": 2.345             # Higher is better
    # }

    return None

def normalize_author_name(name: str) -> str:
    """Normalize author name for comparison (last name only, lowercase)."""
    if not name:
        return ""
    # Take last part of name (usually last name), lowercase, remove special chars
    parts = name.strip().split()
    if parts:
        last_name = parts[-1].lower()
        # Remove common suffixes
        last_name = last_name.replace("jr.", "").replace("sr.", "").replace("iii", "").replace("ii", "")
        return ''.join(c for c in last_name if c.isalnum())
    return ""


def check_author_overlap(original_authors: List[dict], citing_authors: List[dict]) -> bool:
    """
    Check if there's author overlap between original and citing paper.
    Returns True if any author appears in both papers (self-citation).
    """
    if not original_authors or not citing_authors:
        return False

    # Extract and normalize names
    orig_names = set()
    for author in original_authors:
        if isinstance(author, dict):
            name = author.get("name", "")
        else:
            name = str(author)
        normalized = normalize_author_name(name)
        if normalized:
            orig_names.add(normalized)

    citing_names = set()
    for author in citing_authors:
        if isinstance(author, dict):
            name = author.get("name", "")
        else:
            name = str(author)
        normalized = normalize_author_name(name)
        if normalized:
            citing_names.add(normalized)

    # Check for overlap
    return bool(orig_names & citing_names)


def apply_temporal_distribution(citations: List[dict], max_citations: int) -> List[dict]:
    """
    Sample citations with even distribution across time periods (decades).
    If there are 30 years of research, evenly distribute samples across decades.
    """
    if not citations or len(citations) <= max_citations:
        return citations

    # Extract years from citations (assuming they have a 'year' field from S2 API)
    citations_with_years = []
    for citation in citations:
        citing_paper = citation.get("citingPaper", {})
        year = citing_paper.get("year")
        if year:
            citations_with_years.append((year, citation))

    if not citations_with_years:
        # If no year information, fallback to random sampling
        return random.sample(citations, min(max_citations, len(citations)))

    # Sort by year
    citations_with_years.sort(key=lambda x: x[0])

    # Find year range
    min_year = citations_with_years[0][0]
    max_year = citations_with_years[-1][0]
    year_range = max_year - min_year + 1

    if year_range <= 1:
        # All same year or single year, just sample randomly
        return random.sample(citations, min(max_citations, len(citations)))

    # Calculate decade spans
    decades = (year_range + 9) // 10  # Round up to nearest decade
    papers_per_decade = max(1, max_citations // decades)

    # Group citations by decade
    decade_buckets = {}
    for year, citation in citations_with_years:
        decade = (year - min_year) // 10
        if decade not in decade_buckets:
            decade_buckets[decade] = []
        decade_buckets[decade].append(citation)

    # Sample from each decade
    sampled_citations = []
    for decade in sorted(decade_buckets.keys()):
        bucket = decade_buckets[decade]
        sample_count = min(papers_per_decade, len(bucket))
        sampled_citations.extend(random.sample(bucket, sample_count))

    # If we haven't reached max_citations, sample more from largest buckets
    if len(sampled_citations) < max_citations:
        remaining = max_citations - len(sampled_citations)
        unsampled = [c for c in citations if c not in sampled_citations]
        if unsampled:
            additional = random.sample(unsampled, min(remaining, len(unsampled)))
            sampled_citations.extend(additional)

    return sampled_citations[:max_citations]


def calculate_weighted_consensus(
    items: List[CitationItem],
    lambda_decay: float = 0.05,
    favor_newer: bool = True,
    apply_authorship_bias: bool = True,
    authorship_penalty: float = 0.5,
    use_journal_metrics: bool = False,
    journal_metrics: Optional[List[str]] = None,
    invert_metrics: bool = False
) -> float:
    """
    Calculate consensus score with multiple weighting factors:
    - Temporal weighting (newer vs older)
    - Authorship bias (penalize self-citations)
    - Journal metrics (favor high/low quality journals)

    Args:
        items: List of citation items
        lambda_decay: Temporal decay rate
        favor_newer: If True, favor newer research; if False, favor older
        apply_authorship_bias: Apply penalty to self-citations
        authorship_penalty: Weight multiplier for self-citations (0.0-1.0)
        use_journal_metrics: Weight by journal quality
        journal_metrics: Which metrics to use (not implemented yet)
        invert_metrics: Favor less prominent journals
    """
    if not items:
        return 0.0

    current_year = datetime.now().year

    # Find oldest paper if favoring older research
    if not favor_newer:
        oldest_year = min((item.year for item in items if item.year), default=current_year)

    weighted_sum = 0.0
    total_weight = 0.0

    for item in items:
        # Start with base weight of 1.0
        weight = 1.0

        # Apply temporal weighting
        if lambda_decay > 0:
            year = item.year or current_year
            if favor_newer:
                years_ago = max(0, current_year - year)
                temporal_weight = 2.71828 ** (-lambda_decay * years_ago)
            else:
                years_since_oldest = max(0, year - oldest_year)
                temporal_weight = 2.71828 ** (-lambda_decay * years_since_oldest)
            weight *= temporal_weight

        # Apply authorship bias (reduce weight for self-citations)
        if apply_authorship_bias and item.is_self_citation:
            weight *= authorship_penalty

        # Apply journal metrics weighting
        if use_journal_metrics and journal_metrics:
            # Try to get metrics if not already attached to the item
            if not item.journal_metrics and item.journal_name:
                item.journal_metrics = get_journal_metrics(item.journal_name, journal_metrics)

            # If we have metrics, calculate weighted score
            if item.journal_metrics:
                # Calculate average normalized metric score
                metric_scores = []
                for metric in journal_metrics:
                    if metric in item.journal_metrics:
                        score = item.journal_metrics[metric]
                        # Normalize scores to 0-1 range (would need proper normalization in production)
                        # For now, assume scores are already in reasonable ranges
                        metric_scores.append(score)

                if metric_scores:
                    avg_metric = sum(metric_scores) / len(metric_scores)

                    # Invert if requested (favor less prominent journals)
                    if invert_metrics:
                        # Invert the score: high becomes low, low becomes high
                        # Assuming metrics are in 0-10 range, invert around midpoint
                        metric_weight = 2.0 - avg_metric if avg_metric <= 2.0 else 0.5
                    else:
                        # Standard weighting: higher metrics = higher weight
                        # Scale to reasonable weight range (0.5 to 2.0)
                        metric_weight = 0.5 + (avg_metric * 0.15)

                    weight *= metric_weight

        # Calculate contribution to consensus
        if item.polarity == "support":
            contribution = 1.0
        elif item.polarity == "extend":
            contribution = 0.5
        elif item.polarity == "refute":
            contribution = -1.0
        else:  # neutral
            contribution = 0.0

        weighted_sum += contribution * weight
        total_weight += weight

    if total_weight == 0:
        return 0.0

    return weighted_sum / total_weight


# Keep old name for backwards compatibility
def calculate_temporal_weighted_consensus(
    items: List[CitationItem],
    lambda_decay: float = 0.05,
    favor_newer: bool = True
) -> float:
    """Legacy function - use calculate_weighted_consensus instead."""
    return calculate_weighted_consensus(items, lambda_decay, favor_newer)


def calculate_trend_analysis(items: List[CitationItem]) -> Optional[dict]:
    """
    Calculate citation trend analysis based on publication years.
    Returns trend direction, momentum score, and yearly citation distribution.
    """
    from .models import TrendAnalysis

    if not items:
        return None

    current_year = datetime.now().year
    recent_years_threshold = 3  # Last 3 years are considered "recent"

    # Count citations by year
    citations_by_year = {}
    recent_citations = 0
    historical_citations = 0

    for item in items:
        year = item.year
        if year:
            citations_by_year[year] = citations_by_year.get(year, 0) + 1

            # Count recent vs historical
            if current_year - year <= recent_years_threshold:
                recent_citations += 1
            else:
                historical_citations += 1

    # If no years available, can't calculate trend
    if not citations_by_year:
        return None

    # Calculate momentum score
    # Momentum = (recent_rate) / (historical_rate)
    # where rate = citations / years

    # Check if we have enough historical data for meaningful trend analysis
    min_historical_citations = 3  # Require at least 3 historical citations for comparison

    if historical_citations >= min_historical_citations:
        # We have enough historical data for valid comparison
        historical_years = len([y for y in citations_by_year.keys() if current_year - y > recent_years_threshold])
        historical_rate = historical_citations / max(1, historical_years)
        recent_rate = recent_citations / recent_years_threshold if recent_years_threshold > 0 else 0

        if historical_rate > 0:
            momentum_score = recent_rate / historical_rate
        else:
            momentum_score = recent_rate

        # Determine trend direction based on momentum
        if momentum_score >= 1.3:
            trend_direction = "trending_up"
            explanation = f"Research is gaining momentum! Citations have increased {momentum_score:.1f}x compared to historical average."
        elif momentum_score <= 0.7:
            trend_direction = "declining"
            explanation = f"Citation rate has declined to {momentum_score:.1f}x of historical average."
        else:
            trend_direction = "stable"
            explanation = f"Citations are relatively stable at {momentum_score:.1f}x of historical average."
    else:
        # Insufficient historical data - all or most citations are recent
        momentum_score = 1.0
        trend_direction = "stable"

        if historical_citations == 0:
            explanation = f"All {recent_citations} citations are from the last {recent_years_threshold} years. Insufficient historical data to assess trend."
        else:
            explanation = f"Mostly recent activity ({recent_citations} recent vs {historical_citations} historical). Insufficient historical data for reliable trend assessment."

    return TrendAnalysis(
        trend_direction=trend_direction,
        momentum_score=round(momentum_score, 2),
        citations_by_year={str(k): v for k, v in sorted(citations_by_year.items())},
        recent_citations_count=recent_citations,
        historical_citations_count=historical_citations,
        explanation=explanation
    )

# --- Rate Limiter (shared for both Semantic Scholar and OpenRouter) ---
class RateLimiter:
    def __init__(self, requests_per_second: float = 1.0):
        self.min_interval = 1.0 / requests_per_second
        self.last_request_time = 0
        self.lock = asyncio.Lock()

    async def acquire(self):
        async with self.lock:
            now = time.time()
            time_since_last = now - self.last_request_time
            if time_since_last < self.min_interval:
                sleep_time = self.min_interval - time_since_last
                await asyncio.sleep(sleep_time)
            self.last_request_time = time.time()

# Global rate limiters
# OpenRouter: Paid accounts with paid models have much higher limits
# Using 2 RPS (0.5s between requests) for paid tier with google/gemini-2.5-flash
openrouter_rate_limiter = RateLimiter(requests_per_second=2.0)  # 2 requests per second for paid tier
s2_rate_limiter = RateLimiter(requests_per_second=1.0)  # 1 RPS for Semantic Scholar

# --- Live Classification (OpenRouter) ---
SYSTEM_PROMPT = (
    "You are a scientific citation analyzer with expertise in analyzing citation relationships. "
    "You MUST respond with ONLY a JSON object, nothing else. No explanatory text before or after the JSON."
)

USER_TEMPLATE = (
    'Classify how this citing paper relates to the cited work as one of: support, refute, extend, or neutral.\n\n'
    'The information provided may include:\n'
    '- Citation context: How the citing paper explicitly mentions the cited work\n'
    '- Citing paper abstract: Summary of the citing paper\n'
    '- Citing paper title: If no abstract is available, infer the relationship from the title\n'
    '- Secondary evidence: How others cite the citing paper (if available)\n\n'
    'Citation information:\n"""{snippet}"""\n\n'
    'Classification guidelines with heuristics:\n\n'
    '1. SUPPORT (validates/confirms):\n'
    '   - Successfully replicates or reproduces the cited work\'s results\n'
    '   - Provides additional empirical evidence supporting the claims\n'
    '   - Uses the method/approach successfully and confirms its effectiveness\n'
    '   - Cites as authoritative evidence for a claim\n'
    '   - Shows consistent/compatible results in a different context\n'
    '   Confidence heuristics:\n'
    '   - High (0.8-1.0): Explicit replication/validation with clear results\n'
    '   - Medium (0.5-0.7): Indirect support through successful use/application\n'
    '   - Low (0.3-0.4): Implied support without detailed validation\n\n'
    '2. EXTEND (builds upon):\n'
    '   - Identifies and addresses limitations or gaps\n'
    '   - Proposes improvements or optimizations\n'
    '   - Applies the approach in a novel context/domain\n'
    '   - Combines with other methods for enhanced results\n'
    '   - Uses as foundation for a new method/approach\n'
    '   Confidence heuristics:\n'
    '   - High (0.8-1.0): Clear advancement with empirical improvements\n'
    '   - Medium (0.5-0.7): Meaningful modifications with some results\n'
    '   - Low (0.3-0.4): Minor tweaks or theoretical extensions\n\n'
    '3. REFUTE (challenges/contradicts):\n'
    '   - Shows contradictory empirical results\n'
    '   - Identifies fundamental flaws in methodology\n'
    '   - Demonstrates limitations that invalidate claims\n'
    '   - Provides counter-evidence or counter-examples\n'
    '   - Shows failures in replication attempts\n'
    '   Confidence heuristics:\n'
    '   - High (0.8-1.0): Strong empirical evidence contradicting claims\n'
    '   - Medium (0.5-0.7): Identified significant limitations/issues\n'
    '   - Low (0.3-0.4): Theoretical objections or edge cases\n\n'
    '4. NEUTRAL (references without clear position):\n'
    '   - Mentions in background/related work\n'
    '   - Lists as one of many approaches\n'
    '   - Uses as example without evaluating\n'
    '   - Cites for terminology or definitions\n'
    '   - No clear stance on validity/effectiveness\n'
    '   Confidence heuristics:\n'
    '   - High (0.8-1.0): Clearly informational/background reference\n'
    '   - Medium (0.5-0.7): Context unclear but no evaluative content\n'
    '   - Low (0.3-0.4): Limited information to determine relationship\n\n'
    'Additional heuristics:\n'
    '1. Look for temporal clues (e.g., "previously", "recently", "building on")\n'
    '2. Identify comparison language ("better", "worse", "similar to", "unlike")\n'
    '3. Note experimental language ("replicate", "validate", "test", "evaluate")\n'
    '4. Consider citation location (methods, results, background, discussion)\n'
    '5. Check for qualifying words ("however", "although", "nonetheless")\n'
    '6. If secondary evidence available, use it to corroborate relationship\n\n'
    'Conservative confidence policy:\n'
    '- Limited context (title only): cap confidence at 0.4\n'
    '- No explicit relationship terms: cap at 0.6\n'
    '- No empirical/experimental evidence: cap at 0.7\n'
    '- Multiple interpretations possible: reduce by 0.2\n\n'
    'Respond with ONLY this JSON format (no other text):\n'
    '{{"polarity": "support|refute|extend|neutral", "confidence": 0.0-1.0, "explanation": "brief reason with key evidence"}}'
)

async def _classify_snippet(session: httpx.AsyncClient, snippet: str, retries: int = 3) -> dict:
    """Classify a single citation snippet using OpenRouter API with rate limiting and retry logic."""
    for attempt in range(retries):
        try:
            # Apply rate limiting before making the request
            await openrouter_rate_limiter.acquire()

            api_key = os.getenv('OPENROUTER_API_KEY', '').strip()
            resp = await session.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "HTTP-Referer": "http://localhost:8000",  # Optional but recommended
                    "X-Title": "GNDTruth"  # Optional app identifier
                },
                json={
                    "model": "google/gemini-2.5-flash",
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": USER_TEMPLATE.format(snippet=snippet)}
                    ],
                    "response_format": {"type": "json_object"}
                },
                timeout=15
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"].strip()

            # Try to parse the JSON, handling cases where model adds extra text
            if not content:
                raise ValueError("Empty response from model")

            # If content doesn't start with {, try to find JSON in the response
            if not content.startswith('{'):
                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    content = json_match.group(0)
                else:
                    raise ValueError(f"No JSON found in response: {content[:100]}")

            return json.loads(content)

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                # Rate limited - wait longer and retry
                wait_time = (attempt + 1) * 5  # 5, 10, 15 seconds
                print(f"Rate limited (429), waiting {wait_time}s before retry {attempt + 1}/{retries}")
                await asyncio.sleep(wait_time)
                continue
            else:
                # Other HTTP error, don't retry
                return {"polarity": "neutral", "confidence": 0.0, "explanation": f"HTTP {e.response.status_code}: {str(e)[:100]}"}

        except json.JSONDecodeError as e:
            return {"polarity": "neutral", "confidence": 0.0, "explanation": f"JSON parse error: {str(e)[:100]}"}

        except Exception as e:
            # For other errors, retry might help
            if attempt < retries - 1:
                print(f"Error on attempt {attempt + 1}/{retries}: {str(e)[:100]}")
                await asyncio.sleep(2)
                continue
            else:
                return {"polarity": "neutral", "confidence": 0.0, "explanation": f"error: {str(e)[:100]}"}

    # If all retries exhausted
    return {"polarity": "neutral", "confidence": 0.0, "explanation": "All retry attempts exhausted"}

async def classify_citations_live(citations: List[dict]) -> List[CitationItem]:
    """Classify multiple citations using OpenRouter API with rate limiting.

    Enhancements:
    - Include secondary evidence (citations-of-citing-paper) when available by appending to the prompt.
    - Validate model outputs to ensure polarity and confidence are sane.
    - Return CitationItem objects with optional `secondary_evidence` field populated.
    """
    valid_citations = [c for c in citations if c.get("snippet")]
    print(f"Classifying {len(valid_citations)} citations with rate limiting (2 requests/second)...")

    async with httpx.AsyncClient() as session:
        tasks = []
        for c in valid_citations:
            # Build an augmented snippet including any secondary evidence
            snippet = c["snippet"]
            secondary = c.get("secondary") or []
            if secondary:
                # Append a short summary of secondary evidence to the prompt to help the LLM
                sec_parts = []
                for s in secondary[:5]:
                    t = s.get("title") or s.get("citing_paper_id") or "unknown"
                    snip = s.get("snippet") or ""
                    sec_parts.append(f"- {t}: {snip[:300]}")
                snippet = snippet + "\n\nSecondary evidence (how others cite the citing paper):\n" + "\n".join(sec_parts)

            tasks.append(_classify_snippet(session, snippet))

        all_classifications = await asyncio.gather(*tasks)

    items: List[CitationItem] = []
    ALLOWED = {"support", "refute", "extend", "neutral"}
    for c, res in zip(valid_citations, all_classifications):
        paper_id = c.get("citing_paper_id") or "unknown"

        # Normalize and validate response
        polarity = res.get("polarity") if isinstance(res.get("polarity"), str) else None
        if polarity not in ALLOWED:
            polarity = "neutral"

        try:
            confidence = float(res.get("confidence", 0.0))
        except Exception:
            confidence = 0.0
        # Clamp confidence to [0,1]
        confidence = max(0.0, min(1.0, confidence))

        explanation = res.get("explanation", "")

        # Extract author names for display
        author_names = None
        if c.get("authors"):
            author_names = [auth.get("name") if isinstance(auth, dict) else str(auth) for auth in c.get("authors", [])]

        items.append(CitationItem(
            citing_paper_id=paper_id,
            title=c.get("title"),
            snippet=c["snippet"],
            polarity=polarity,
            confidence=confidence,
            explanation=explanation,
            year=c.get("year"),
            authors=author_names,
            is_self_citation=c.get("is_self_citation", False),
            journal_name=c.get("journal_name"),
            journal_metrics=c.get("journal_metrics"),
            secondary_evidence=c.get("secondary") or None,
        ))

    print(f"Classification complete: {len(items)} items")
    return items

# --- Live Citations (Semantic Scholar) with Rate Limiting ---
S2_BASE_URL = "https://api.semanticscholar.org/graph/v1"
S2_FIELDS = "title,contexts,abstract,year,authors,venue,publicationVenue"  # Fetch rich metadata including journal info

def normalize_paper_id(paper_id: str) -> str:
    """
    Normalize paper ID to Semantic Scholar format.
    - arXiv IDs: Add 'arXiv:' prefix if missing
    - DOIs: Use as-is
    """
    paper_id = paper_id.strip()

    # If it looks like an arXiv ID (digits.digits), add the arXiv: prefix
    # arXiv IDs are typically YYMM.NNNNN format
    if paper_id and not paper_id.startswith(('arXiv:', 'DOI:', 'PMID:', 'CorpusId:')):
        # Check if it matches arXiv pattern (4 digits, dot, 4-5 digits)
        import re
        if re.match(r'^\d{4}\.\d{4,5}$', paper_id):
            return f"arXiv:{paper_id}"

    return paper_id

async def fetch_citations_live(
    paper_id: str,
    max_citations: int = 20,
    depth: int = 1,
    follow_up_limit: int = 5,
    original_authors: Optional[List[dict]] = None
) -> List[dict]:
    """Fetches citation data with 1 RPS rate limiting for Semantic Scholar API.

    If `depth >= 2`, also fetches a small number (`follow_up_limit`) of citations of each citing paper
    (i.e., 2-hop / citations-of-citations) and attaches them under the key `secondary` for each citation.

    Args:
        paper_id: Paper to fetch citations for
        max_citations: Maximum citations to fetch
        depth: Citation depth (1 or 2)
        follow_up_limit: Secondary citations per paper if depth >= 2
        original_authors: Authors of original paper for self-citation detection
    """
    # Normalize the paper ID format
    normalized_id = normalize_paper_id(paper_id)
    print(f"Fetching citations for paper: {paper_id} (normalized to: {normalized_id})")

    url = f"{S2_BASE_URL}/paper/{normalized_id}/citations?fields={S2_FIELDS}&limit={max_citations}"
    headers = {}

    # Add API key if available (increases rate limit)
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if api_key:
        headers["x-api-key"] = api_key

    try:
        # Apply rate limiting (1 RPS for free tier)
        await s2_rate_limiter.acquire()

        # Fetch citation data
        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json().get("data", [])

    # Build output, fetching individual paper abstracts if needed
        output: List[Dict] = []
        print(f"Enriching citations with abstracts...")

        async with httpx.AsyncClient() as client:
            for i, row in enumerate(data):
                cited_paper = row.get("citingPaper", {})
                paper_id = cited_paper.get("paperId") or "unknown"
                title = cited_paper.get("title") or "Unknown Title"

                # Get citation context
                contexts = cited_paper.get("contexts") or []
                abstract = cited_paper.get("abstract") or ""

                # If no abstract in citation response, fetch it separately
                if not abstract and paper_id != "unknown":
                    try:
                        # Apply rate limiting for individual paper fetch
                        await s2_rate_limiter.acquire()

                        paper_url = f"{S2_BASE_URL}/paper/{paper_id}?fields=abstract"
                        paper_response = await client.get(paper_url, headers=headers, timeout=10)

                        if paper_response.status_code == 200:
                            paper_data = paper_response.json()
                            abstract = paper_data.get("abstract") or ""
                            if abstract:
                                print(f"  [{i+1}/{len(data)}] Fetched abstract for: {title[:60]}...")
                    except Exception as e:
                        print(f"  Could not fetch abstract for {paper_id}: {str(e)[:50]}")

                # Build rich snippet combining context and abstract
                snippet_parts = []

                # Add citation context if available
                if contexts and contexts[0] != "Cites the work.":
                    snippet_parts.append(f"Citation context: {contexts[0]}")

                # Add abstract for richer understanding
                if abstract:
                    # Truncate abstract to 500 chars to avoid token limits
                    abstract_truncated = abstract[:500] + "..." if len(abstract) > 500 else abstract
                    snippet_parts.append(f"Citing paper abstract: {abstract_truncated}")
                else:
                    # If no abstract available, use title to provide context
                    # The LLM can infer relationships from paper titles in the same domain
                    snippet_parts.append(f"Citing paper title: {title}")

                # Construct final snippet
                if snippet_parts:
                    snippet = " | ".join(snippet_parts)
                else:
                    snippet = "Cites the work."

                # Extract year from citing paper
                year = cited_paper.get("year")

                # Extract authors and check for self-citation
                authors = cited_paper.get("authors", [])
                is_self_citation = check_author_overlap(original_authors or [], authors) if original_authors else False

                # Extract journal/venue information
                venue = cited_paper.get("venue") or ""
                pub_venue = cited_paper.get("publicationVenue") or {}
                journal_name = venue or pub_venue.get("name") or None

                output.append({
                    "citing_paper_id": paper_id,
                    "title": title,
                    "snippet": snippet,
                    "year": year,
                    "authors": authors,
                    "is_self_citation": is_self_citation,
                    "journal_name": journal_name,
                })

        # If depth >= 2, fetch a small set of citations-of-citations for each citing paper
        if depth >= 2 and output:
            print("Fetching secondary (2-hop) citations for each citing paper...")
            async with httpx.AsyncClient() as client2:
                for idx, entry in enumerate(output):
                    cid = entry.get("citing_paper_id")
                    if not cid or cid == "unknown":
                        continue
                    try:
                        await s2_rate_limiter.acquire()
                        sec_url = f"{S2_BASE_URL}/paper/{cid}/citations?fields={S2_FIELDS}&limit={follow_up_limit}"
                        sec_resp = await client2.get(sec_url, headers=headers, timeout=20)
                        sec_resp.raise_for_status()
                        sec_data = sec_resp.json().get("data", [])

                        secondary_list: List[Dict] = []
                        for srow in sec_data:
                            sp = srow.get("citingPaper", {})
                            spid = sp.get("paperId") or "unknown"
                            stitle = sp.get("title") or "Unknown Title"
                            scontexts = sp.get("contexts") or []
                            sabstract = sp.get("abstract") or ""
                            if not sabstract and spid != "unknown":
                                # try to fetch abstract for the secondary paper
                                try:
                                    await s2_rate_limiter.acquire()
                                    single_url = f"{S2_BASE_URL}/paper/{spid}?fields=abstract"
                                    single_resp = await client2.get(single_url, headers=headers, timeout=10)
                                    if single_resp.status_code == 200:
                                        single_data = single_resp.json()
                                        sabstract = single_data.get("abstract") or ""
                                except Exception:
                                    pass

                            snippet_parts = []
                            if scontexts and scontexts[0] != "Cites the work.":
                                snippet_parts.append(f"Citation context: {scontexts[0]}")
                            if sabstract:
                                ab_trunc = sabstract[:400] + "..." if len(sabstract) > 400 else sabstract
                                snippet_parts.append(f"Abstract: {ab_trunc}")
                            else:
                                snippet_parts.append(f"Title: {stitle}")

                            ssnippet = " | ".join(snippet_parts) if snippet_parts else "Cites the work."
                            secondary_list.append({
                                "citing_paper_id": spid,
                                "title": stitle,
                                "snippet": ssnippet,
                            })

                        entry["secondary"] = secondary_list
                        print(f"  [{idx+1}/{len(output)}] fetched {len(secondary_list)} secondary citations for {entry.get('title')[:60]}")
                    except httpx.HTTPStatusError as e:
                        print(f"  Could not fetch secondary citations for {cid}: HTTP {e.response.status_code}")
                    except Exception as e:
                        print(f"  Error fetching secondary citations for {cid}: {str(e)[:80]}")

        print(f"Successfully fetched {len(output)} citations for paper {normalized_id}")
        return output

    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            print(f"Paper ID '{normalized_id}' not found in Semantic Scholar")
            print(f"  Original input: '{paper_id}'")
            print(f"  Try using a Semantic Scholar paper ID, DOI, or arXiv ID")
            return []
        elif e.response.status_code == 429:
            print(f"Rate limited by Semantic Scholar API. Please add a SEMANTIC_SCHOLAR_API_KEY or wait.")
            return []
        else:
            print(f"HTTP error {e.response.status_code}: {e}")
            print(f"  URL attempted: {url}")
            return []
    except Exception as e:
        print(f"Error fetching citations: {e}")
        print(f"  Paper ID: {paper_id} (normalized: {normalized_id})")
        return []
