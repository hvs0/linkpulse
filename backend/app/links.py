"""HTTP routes for creating, inspecting and following short links."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .config import BASE_URL
from .db import get_db
from .models import Link
from .schemas import LinkCreate, LinkOut
from .shortcode import new_code

MAX_URL_LENGTH = 2048
# How many times to retry when a random code is already taken.
MAX_CODE_ATTEMPTS = 5

router = APIRouter()


def to_out(link: Link) -> LinkOut:
    """Convert an ORM row into the public response shape."""
    return LinkOut(
        code=link.code,
        target_url=link.target_url,
        short_url=f"{BASE_URL.rstrip('/')}/s/{link.code}",
        clicks=link.clicks,
        created_at=link.created_at,
    )


@router.post("/api/links", response_model=LinkOut, status_code=status.HTTP_201_CREATED)
def create_link(payload: LinkCreate, db: Session = Depends(get_db)) -> LinkOut:
    """Create a short link for the submitted URL."""
    target = str(payload.url)
    if len(target) > MAX_URL_LENGTH:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "URL is too long")

    for _ in range(MAX_CODE_ATTEMPTS):
        link = Link(code=new_code(), target_url=target)
        db.add(link)
        try:
            db.commit()
        except IntegrityError:
            # The unique constraint on `code` fired: roll back and draw a new code.
            db.rollback()
            continue
        db.refresh(link)
        return to_out(link)

    raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Could not allocate a code, please retry")


@router.get("/api/links", response_model=list[LinkOut])
def list_links(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[LinkOut]:
    """Return the most recently created links."""
    rows = db.scalars(select(Link).order_by(Link.id.desc()).limit(limit)).all()
    return [to_out(row) for row in rows]


@router.get("/api/links/{code}", response_model=LinkOut)
def get_link(code: str, db: Session = Depends(get_db)) -> LinkOut:
    """Return details and click count for one link."""
    link = db.scalar(select(Link).where(Link.code == code))
    if link is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Link not found")
    return to_out(link)


@router.get("/s/{code}")
def follow_link(code: str, db: Session = Depends(get_db)) -> RedirectResponse:
    """Increment the click counter and redirect to the target URL."""
    # A single UPDATE with `clicks + 1` is atomic, so concurrent clicks are not lost.
    result = db.execute(update(Link).where(Link.code == code).values(clicks=Link.clicks + 1))
    db.commit()
    if result.rowcount == 0:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Link not found")

    target = db.scalar(select(Link.target_url).where(Link.code == code))
    # 307 keeps the request method and avoids caching, so every click reaches this server.
    return RedirectResponse(url=target, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
