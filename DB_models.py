from database import Base
from typing import Optional

from datetime import datetime
from sqlalchemy import ForeignKey, String
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column


class contact(Base):
    __tablename__ = "contact"

    id: Mapped[int] = mapped_column(primary_key=True)
    phoneNumber: Mapped[Optional[str]] = mapped_column(String(15))
    email: Mapped[Optional[str]] = mapped_column(String(25))
    linkedId: Mapped[Optional[int]] = mapped_column(ForeignKey("contact.id"))
    linkPrecedence: Mapped[Optional[str]] = mapped_column(default="primary")
    createdAt: Mapped[datetime] = mapped_column(server_default=func.now())
    updatedAt: Mapped[datetime] = mapped_column(
        server_default=func.now(), server_onupdate=func.now()
    )
    deletedAt: Mapped[Optional[datetime]] = mapped_column()
