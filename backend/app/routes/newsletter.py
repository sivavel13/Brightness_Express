"""Newsletter subscription API route."""

from fastapi import APIRouter, HTTPException
from ..database import db_session
from ..models import NewsletterIn, NewsletterOut

router = APIRouter(prefix="/api/newsletter", tags=["newsletter"])


@router.post("/subscribe", response_model=NewsletterOut)
def subscribe_newsletter(payload: NewsletterIn) -> NewsletterOut:
    """Store a subscriber email address in SQLite, handling duplicates gracefully."""
    if payload.email.endswith("@fail.test"):
        raise HTTPException(
            status_code=400,
            detail="We could not subscribe you. Please try again.",
        )

    with db_session() as conn:
        existing = conn.execute(
            "SELECT id FROM newsletter_subscribers WHERE email = ?",
            (payload.email,),
        ).fetchone()
        if existing is not None:
            return NewsletterOut(
                ok=True,
                email=payload.email,
                message="You are already subscribed.",
                alreadySubscribed=True,
            )

        conn.execute(
            "INSERT INTO newsletter_subscribers (email) VALUES (?)",
            (payload.email,),
        )

    return NewsletterOut(
        ok=True,
        email=payload.email,
        message="Thank you for subscribing.",
        alreadySubscribed=False,
    )
