"""Stripe payment routes for GNDTruth."""
import os
import stripe
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from .auth import current_active_user
from .database import get_async_session
from .db_models import User
from .stripe_service import (
    create_checkout_session,
    create_customer_portal_session,
    handle_checkout_completed,
    handle_subscription_deleted,
    handle_subscription_updated,
    get_pricing_info,
)

router = APIRouter(prefix="/stripe", tags=["payments"])

# Stripe webhook secret
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")


class CheckoutRequest(BaseModel):
    """Request to create a checkout session."""
    tier: str  # 'pro' or 'enterprise'


class CheckoutResponse(BaseModel):
    """Response containing checkout URL."""
    checkout_url: str


class PortalResponse(BaseModel):
    """Response containing customer portal URL."""
    portal_url: str


@router.post("/create-checkout-session", response_model=CheckoutResponse)
async def create_checkout(
    request: CheckoutRequest,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Create a Stripe Checkout session for subscription upgrade.

    Requires authentication.
    """
    if request.tier not in ["pro", "enterprise"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid tier. Must be 'pro' or 'enterprise'"
        )

    # Check if user is already on this tier or higher
    if request.tier == "pro" and user.subscription_tier.value in ["pro", "enterprise"]:
        raise HTTPException(
            status_code=400,
            detail="You are already on Pro or Enterprise tier"
        )

    if request.tier == "enterprise" and user.subscription_tier.value == "enterprise":
        raise HTTPException(
            status_code=400,
            detail="You are already on Enterprise tier"
        )

    try:
        checkout_url = await create_checkout_session(user, request.tier, session)
        return CheckoutResponse(checkout_url=checkout_url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=500, detail=f"Stripe error: {str(e)}")


@router.post("/create-portal-session", response_model=PortalResponse)
async def create_portal(
    user: User = Depends(current_active_user),
):
    """
    Create a Stripe Customer Portal session for subscription management.

    Requires authentication and existing subscription.
    """
    if user.subscription_tier.value == "free":
        raise HTTPException(
            status_code=400,
            detail="You must have an active subscription to access the customer portal"
        )

    try:
        portal_url = await create_customer_portal_session(user)
        return PortalResponse(portal_url=portal_url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=500, detail=f"Stripe error: {str(e)}")


@router.get("/pricing")
async def get_pricing():
    """
    Get pricing information for all tiers.

    No authentication required.
    """
    return get_pricing_info()


@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    session: AsyncSession = Depends(get_async_session)
):
    """
    Handle Stripe webhooks for subscription events.

    This endpoint is called by Stripe when subscription events occur.
    """
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    if not STRIPE_WEBHOOK_SECRET:
        print("[STRIPE] Warning: STRIPE_WEBHOOK_SECRET not set. Skipping verification.")
        # In development, we might allow unverified webhooks
        event = stripe.Event.construct_from(
            await request.json(), stripe.api_key
        )
    else:
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid payload")
        except stripe.error.SignatureVerificationError:
            raise HTTPException(status_code=400, detail="Invalid signature")

    # Handle the event
    event_type = event["type"]
    data_object = event["data"]["object"]

    print(f"[STRIPE] Received webhook: {event_type}")

    if event_type == "checkout.session.completed":
        await handle_checkout_completed(data_object, session)

    elif event_type == "customer.subscription.deleted":
        await handle_subscription_deleted(data_object, session)

    elif event_type == "customer.subscription.updated":
        await handle_subscription_updated(data_object, session)

    elif event_type == "customer.subscription.created":
        # Handle new subscription creation if needed
        print(f"[STRIPE] New subscription created for customer {data_object.get('customer')}")

    elif event_type == "invoice.payment_failed":
        # Handle failed payment
        print(f"[STRIPE] Payment failed for customer {data_object.get('customer')}")

    elif event_type == "invoice.payment_succeeded":
        # Handle successful payment
        print(f"[STRIPE] Payment succeeded for customer {data_object.get('customer')}")

    return {"status": "success"}
