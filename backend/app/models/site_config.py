from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class SiteConfig(Base):
    """Stores cookies and configuration for each realty site."""

    __tablename__ = "site_configs"

    id: Mapped[int] = mapped_column(primary_key=True)
    site: Mapped[str] = mapped_column(String(50), unique=True)  # cian, avito, yandex

    # Cookies stored as JSON
    cookies: Mapped[str | None] = mapped_column(Text, nullable=True)

    # When cookies were last updated
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Is this site enabled for searching
    enabled: Mapped[bool] = mapped_column(default=True)
