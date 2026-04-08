"""
Sightline Billing — Stripe integration for operator subscriptions.

Setup:
  1. Create a Stripe account at https://stripe.com
  2. Get your API keys from https://dashboard.stripe.com/apikeys
  3. Set environment variables:
     export STRIPE_SECRET_KEY=sk_test_...
     export STRIPE_PUBLISHABLE_KEY=pk_test_...
     export STRIPE_WEBHOOK_SECRET=whsec_...
  4. Create a product + price in Stripe Dashboard:
     - Product: "Sightline Operator Plan"
     - Price: $XX/month recurring

Plans:
  - Starter: 1-2 cameras, 1 lot ($29/mo)
  - Pro: 5 cameras, 3 lots ($79/mo)
  - Enterprise: unlimited (custom pricing)
"""

import os
import stripe

# Configure Stripe
stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "")
PUBLISHABLE_KEY = os.environ.get("STRIPE_PUBLISHABLE_KEY", "")

# Price IDs — set these after creating products in Stripe Dashboard
PRICE_IDS = {
    "starter": os.environ.get("STRIPE_PRICE_STARTER", ""),
    "pro": os.environ.get("STRIPE_PRICE_PRO", ""),
    "enterprise": os.environ.get("STRIPE_PRICE_ENTERPRISE", ""),
}

PLANS = {
    "starter": {
        "name": "Starter",
        "price": "$499/mo",
        "spots": "Up to 50 spaces",
        "features": ["Up to 50 monitored spaces", "Real-time AI detection", "Operator dashboard", "Analytics & reports", "Email support"],
    },
    "standard": {
        "name": "Standard",
        "price": "$1,499/mo",
        "spots": "51-200 spaces",
        "features": ["51–200 monitored spaces", "Real-time AI detection", "Advanced analytics", "Priority support"],
    },
    "premium": {
        "name": "Premium",
        "price": "$3,999/mo",
        "spots": "201+ spaces",
        "features": ["201+ monitored spaces", "Multi-lot support", "Advanced analytics + API", "Dedicated account manager", "Ideal for malls, garages, airports"],
    },
    "enterprise": {
        "name": "Enterprise",
        "price": "$10,000-$50,000/mo",
        "spots": "Campus / City / Chain",
        "features": ["Unlimited monitored spaces", "City-wide coverage", "Custom integrations", "SLA guarantee", "Dedicated support team"],
    },
}


def is_configured():
    """Check if Stripe is properly configured."""
    return bool(stripe.api_key and stripe.api_key.startswith("sk_"))


def get_plans():
    """Return available plans."""
    return PLANS


def create_checkout_session(plan_id: str, operator_email: str, success_url: str, cancel_url: str):
    """Create a Stripe Checkout session for an operator to subscribe."""
    if not is_configured():
        return {"ok": False, "message": "Stripe not configured. Set STRIPE_SECRET_KEY env variable."}

    price_id = PRICE_IDS.get(plan_id)
    if not price_id:
        return {"ok": False, "message": f"No Stripe price configured for plan: {plan_id}"}

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            mode="subscription",
            customer_email=operator_email,
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={"plan": plan_id},
        )
        return {"ok": True, "checkout_url": session.url, "session_id": session.id}
    except stripe.error.StripeError as e:
        return {"ok": False, "message": str(e)}


def create_portal_session(customer_id: str, return_url: str):
    """Create a Stripe Customer Portal session for managing subscription."""
    if not is_configured():
        return {"ok": False, "message": "Stripe not configured."}

    try:
        session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=return_url,
        )
        return {"ok": True, "portal_url": session.url}
    except stripe.error.StripeError as e:
        return {"ok": False, "message": str(e)}


def handle_webhook(payload, sig_header):
    """Handle Stripe webhook events."""
    webhook_secret = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
    if not webhook_secret:
        return {"ok": False, "message": "Webhook secret not configured"}

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except (ValueError, stripe.error.SignatureVerificationError) as e:
        return {"ok": False, "message": str(e)}

    event_type = event["type"]
    data = event["data"]["object"]

    if event_type == "checkout.session.completed":
        # Operator subscribed successfully
        customer_email = data.get("customer_email")
        plan = data.get("metadata", {}).get("plan")
        customer_id = data.get("customer")
        print(f"[Billing] New subscription: {customer_email} -> {plan} (customer: {customer_id})")
        # TODO: Update operator record in DB with customer_id and plan

    elif event_type == "invoice.payment_succeeded":
        customer_id = data.get("customer")
        print(f"[Billing] Payment succeeded for customer: {customer_id}")

    elif event_type == "invoice.payment_failed":
        customer_id = data.get("customer")
        print(f"[Billing] Payment FAILED for customer: {customer_id}")
        # TODO: Notify operator, maybe suspend service

    elif event_type == "customer.subscription.deleted":
        customer_id = data.get("customer")
        print(f"[Billing] Subscription cancelled for customer: {customer_id}")
        # TODO: Downgrade or suspend operator

    return {"ok": True, "event": event_type}
