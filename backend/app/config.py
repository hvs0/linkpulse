"""Runtime configuration read from environment variables."""
import os

# SQLAlchemy URL. SQLite is the default for local development; set
# DATABASE_URL=postgresql+psycopg://... in containers and production.
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./linkpulse.db")

# Public base URL used when building short links returned to clients.
BASE_URL: str = os.getenv("BASE_URL", "http://localhost:8000")
