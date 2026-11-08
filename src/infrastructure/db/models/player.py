from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, Index
from infrastructure.db.engine import Base 

class PlayerModel(Base):
    __tablename__ = "Players"
    
    ID: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    Name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    
    __table_args__ = (
        Index("ix_players_name", "Name"), 
    )
    
    def __repr__(self) -> str:
        return f"PlayerModel<ID={self.ID}, Name={self.Name}>"