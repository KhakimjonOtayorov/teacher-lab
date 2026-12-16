"""Bootstrap database tables for the first self-hosted MVP deployment.

For mature production deployments, replace create_all with reviewed Alembic migrations.
"""
from app import models  # noqa: F401
from app.db import Base, engine

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("DARS LAB database tables are ready.")
