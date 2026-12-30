from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Search(Base):
    __tablename__ = "searches"

    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Search criteria (JSON)
    criteria: Mapped[str] = mapped_column(Text)  # JSON

    # Ranking weights (JSON)
    ranking_weights: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON

    # Status: pending, running, completed, failed
    status: Mapped[str] = mapped_column(String(50), default="pending")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Results
    results: Mapped[list["SearchResult"]] = relationship(
        back_populates="search", cascade="all, delete-orphan"
    )


class SearchResult(Base):
    __tablename__ = "search_results"

    id: Mapped[int] = mapped_column(primary_key=True)
    search_id: Mapped[int] = mapped_column(ForeignKey("searches.id"))
    flat_id: Mapped[int] = mapped_column(ForeignKey("flats.id"))

    # Ranking score
    score: Mapped[float] = mapped_column(Float, default=0.0)

    search: Mapped["Search"] = relationship(back_populates="results")
