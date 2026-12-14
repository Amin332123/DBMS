
from datetime import date
from sqlalchemy import Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Affectation(Base) : 
    __tablename__ = "affectations"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    idclient: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True , nullable=False)
    idgestionnaire: Mapped[int] = mapped_column(ForeignKey("users.id") , index=True , nullable=False)
    data_affection: Mapped[int] = mapped_column(Date , nullable=False)
    
