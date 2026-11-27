from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from tennis_scoreboard.infrastructure.db.engine import Base


class MatchModel(Base):
    __tablename__ = "Matches"

    ID: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    UUID: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    Player1: Mapped[int] = mapped_column(
        Integer, ForeignKey("Players.ID"), nullable=False
    )
    Player2: Mapped[int] = mapped_column(
        Integer, ForeignKey("Players.ID"), nullable=False
    )
    Winner: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("Players.ID"), nullable=True
    )
    score_json: Mapped[str] = mapped_column("Score", String(500), nullable=False)

    def __repr__(self) -> str:
        return f"MatchModel<ID={self.ID}, UUID={self.UUID},\
        Player1={self.Player1}, Player2={self.Player2}>"
