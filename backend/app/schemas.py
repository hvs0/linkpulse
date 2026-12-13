"""Request and response schemas (Pydantic models)."""
from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class LinkCreate(BaseModel):
    """Body for creating a short link."""

    # HttpUrl rejects anything that is not an absolute URL, so ftp:, javascript: and similar are refused.
    url: HttpUrl = Field(..., description="Absolute http or https URL to shorten")


class LinkOut(BaseModel):
    """A short link as returned by the API."""

    code: str
    target_url: str
    short_url: str
    clicks: int
    created_at: datetime
