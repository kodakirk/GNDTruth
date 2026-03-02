"""Stripe payment service for GNDTruth subscriptions."""
import os
import stripe
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from .db_models import User, SubscriptionTier

# Initialize Stripe with API key
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

# Stripe price IDs (set these after creating products in Stripe Dashboard)
STRIPE_PRICE_IDS = {
    "pro_monthly": os.getenv("STRIPE_PRO_PRICE_ID", "price_pro_monthly_placeholder"),
    "enterprise_monthly": os.getenv("STRIPE_ENTERPRISE_PRICE_ID", "price_enterprise_monthly_placeholder"),
}

# Success/cancel URLs
SUCCESS_URL = os.getenv("STRIPE_SUCCESS_URL", "http://localhost:8501?payment=success")
CANCEL_URL = os.getenv("STRIPE_CANCEL_URL", "http://localhost:8501?payment=cancelled")


async def create_checkout_session(
    user: User,
    tier: str,
    session: AsyncSession
) -> str:
    """
    Create a Stripe Checkout session for subscription upgrade.

    Args:
        user: The user upgrading their subscription
        tier: Either 'pro' or 'enterprise'
        session: Database session

    Returns:
        Checkout session URL
    """
    # Get the price ID for the requested tier
    price_id = STRIPE_PRICE_IDS.get(f"{tier}_monthly")

    if not price_id or "placeholder" in price_id:
        raise ValueError(
            f"Stripe price ID not configured for {tier}. "
            "Please set STRIPE_PRO_PRICE_ID and STRIPE_ENTERPRISE_PRICE_ID in .env"
        )

    # Create or get Stripe customer
    if not user.stripe_customer_id:
        customer = stripe.Customer.create(
            email=user.email,
            metadata={
                "user_id": user.id,
                "full_name": user.full_name or ""
            }
        )
        user.stripe_customer_id = customer.id
        await session.commit()

    # Create checkout session
    checkout_session = stripe.checkout.Session.create(
        customer=user.stripe_customer_id,
        mode="subscription",
        line_items=[{
            "price": price_id,
            "quantity": 1,
        }],
        success_url=SUCCESS_URL,
        cancel_url=CANCEL_URL,
        metadata={
            "user_id": user.id,
            "tier": tier,
        },
        allow_promotion_codes=True,
    )

    return checkout_session.url


async def create_customer_portal_session(user: User) -> str:
    """
    Create a Stripe Customer Portal session for subscription management.

    Args:
        user: The user managing their subscription

    Returns:
        Customer portal URL
    """
    if not user.stripe_customer_id:
        raise ValueError("User has no Stripe customer ID")

    portal_session = stripe.billing_portal.Session.create(
        customer=user.stripe_customer_id,
        return_url=os.getenv("STRIPE_RETURN_URL", "http://localhost:8501"),
    )

    return portal_session.url


async def handle_checkout_completed(
    checkout_session: dict,
    db_session: AsyncSession
):
    """
    Handle successful checkout completion.

    Args:
        checkout_session: Stripe checkout session object
        db_session: Database session
    """
    user_id = int(checkout_session["metadata"]["user_id"])
    tier = checkout_session["metadata"]["tier"]
    subscription_id = checkout_session.get("subscription")

    # Get user from database
    stmt = select(User).where(User.id == user_id)
    result = await db_session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        print(f"[STRIPE] User {user_id} not found for checkout completion")
        return

    # Update user subscription
    if tier == "pro":
        user.subscription_tier = SubscriptionTier.PRO
    elif tier == "enterprise":
        user.subscription_tier = SubscriptionTier.ENTERPRISE

    user.stripe_subscription_id = subscription_id

    await db_session.commit()

    print(f"[STRIPE] User {user.email} upgraded to {tier.upper()}")


async def handle_subscription_deleted(
    subscription: dict,
    db_session: AsyncSession
):
    """
    Handle subscription cancellation/deletion.

    Args:
        subscription: Stripe subscription object
        db_session: Database session
    """
    customer_id = subscription["customer"]

    # Find user by Stripe customer ID
    stmt = select(User).where(User.stripe_customer_id == customer_id)
    result = await db_session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        print(f"[STRIPE] User not found for customer {customer_id}")
        return

    # Downgrade to free tier
    user.subscription_tier = SubscriptionTier.FREE
    user.stripe_subscription_id = None

    await db_session.commit()

    print(f"[STRIPE] User {user.email} downgraded to FREE (subscription cancelled)")


async def handle_subscription_updated(
    subscription: dict,
    db_session: AsyncSession
):
    """
    Handle subscription updates (e.g., tier changes).

    Args:
        subscription: Stripe subscription object
        db_session: Database session
    """
    customer_id = subscription["customer"]
    status = subscription["status"]

    # Find user by Stripe customer ID
    stmt = select(User).where(User.stripe_customer_id == customer_id)
    result = await db_session.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        print(f"[STRIPE] User not found for customer {customer_id}")
        return

    # Handle subscription status changes
    if status in ["active", "trialing"]:
        # Subscription is active - determine tier from price ID
        price_id = subscription["items"]["data"][0]["price"]["id"]

        if price_id == STRIPE_PRICE_IDS["pro_monthly"]:
            user.subscription_tier = SubscriptionTier.PRO
        elif price_id == STRIPE_PRICE_IDS["enterprise_monthly"]:
            user.subscription_tier = SubscriptionTier.ENTERPRISE

        user.stripe_subscription_id = subscription["id"]

    elif status in ["canceled", "incomplete_expired", "unpaid"]:
        # Subscription ended - downgrade to free
        user.subscription_tier = SubscriptionTier.FREE
        user.stripe_subscription_id = None

    await db_session.commit()

    print(f"[STRIPE] User {user.email} subscription updated: {status}")


def get_pricing_info() -> dict:
    """Get pricing information for display."""
    return {
        "free": {
            "name": "Free",
            "price": 0,
            "analyses_per_month": 10,
            "features": [
                "10 paper analyses per month",
                "Citation network analysis",
                "Consensus scoring",
                "ElevenLabs TTS",
                "Solana verification",
            ]
        },
        "pro": {
            "name": "Pro",
            "price": 29,
            "analyses_per_month": 100,
            "features": [
                "100 paper analyses per month",
                "Everything in Free",
                "Analysis history",
                "Export to CSV/PDF",
                "Priority support",
                "API access",
            ]
        },
        "enterprise": {
            "name": "Enterprise",
            "price": 299,
            "analyses_per_month": "Unlimited",
            "features": [
                "Unlimited analyses",
                "Everything in Pro",
                "Team collaboration",
                "Custom integrations",
                "Dedicated support",
                "Advanced analytics",
                "SLA guarantee",
            ]
        }
    }
