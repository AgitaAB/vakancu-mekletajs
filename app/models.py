from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class DarbaDevejs(Base):
    __tablename__ = "darba_devejs"
    reg_nr: Mapped[str] = mapped_column(String(20), primary_key=True)
    nosaukums: Mapped[str] = mapped_column(String(300))
    vakances: Mapped[list["Vakance"]] = relationship(back_populates="darba_devejs")


class Kategorija(Base):
    __tablename__ = "kategorija"
    id: Mapped[int] = mapped_column(primary_key=True)
    nosaukums: Mapped[str] = mapped_column(String(120), unique=True)
    vakances: Mapped[list["Vakance"]] = relationship(back_populates="kategorija")


class Vakance(Base):
    __tablename__ = "vakance"
    id: Mapped[int] = mapped_column(primary_key=True)
    nva_nr: Mapped[str] = mapped_column(String(30), unique=True)
    nosaukums: Mapped[str] = mapped_column(String(200))
    # RESTRICT: kategoriju ar vakancēm dzēst nedrīkst
    kategorija_id: Mapped[int] = mapped_column(ForeignKey("kategorija.id", ondelete="RESTRICT"))
    # RESTRICT: darba devēju, kuram ir vakances, dzēst nedrīkst
    darba_devejs_reg_nr: Mapped[str | None] = mapped_column(
        ForeignKey("darba_devejs.reg_nr", ondelete="RESTRICT"), nullable=True)
    alga_no: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    alga_lidz: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    slodze: Mapped[str] = mapped_column(String(60), default="")
    vieta: Mapped[str] = mapped_column(String(200), default="")
    pieteiksanas_termins: Mapped[date | None] = mapped_column(Date, nullable=True)
    atjaunots: Mapped[date | None] = mapped_column(Date, nullable=True)
    saite: Mapped[str] = mapped_column(String(300), default="")
    kategorija: Mapped[Kategorija] = relationship(back_populates="vakances")
    darba_devejs: Mapped[DarbaDevejs | None] = relationship(back_populates="vakances")
    saglabata: Mapped["Saglabata | None"] = relationship(
        back_populates="vakance", cascade="all, delete-orphan", uselist=False
    )


class Saglabata(Base):
    __tablename__ = "saglabata_vakance"
    id: Mapped[int] = mapped_column(primary_key=True)
    # CASCADE: izdzēšot vakanci, pazūd arī tās saglabājums
    vakance_id: Mapped[int] = mapped_column(
        ForeignKey("vakance.id", ondelete="CASCADE"), unique=True
    )
    piezime: Mapped[str] = mapped_column(Text, default="")
    vakance: Mapped[Vakance] = relationship(back_populates="saglabata")
