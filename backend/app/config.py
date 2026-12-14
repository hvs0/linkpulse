"""Runtime configuration read from environment variables."""
import os

# SQLAlchemy URL. SQLite is the default for local development; set
# DATABASE_URL=postgresql+psycopg://... in containers and production.
_raw_database_url: str = os.getenv("DATABASE_URL", "sqlite:///./linkpulse.db")
# Hosts such as Neon hand out plain postgresql:// URLs. Point SQLAlchemy at the psycopg driver we install.
DATABASE_URL: str = _raw_database_url.replace("postgresql://", "postgresql+psycopg://", 1)

# Public base URL used when building short links returned to clients.
BASE_URL: str = os.getenv("BASE_URL", "http://localhost:8000")
