"""Kopīgā lasīšanas loģika: to izmanto gan lapa, gan MCP serveris (vieni un tie paši dati)."""
from sqlalchemy import func, or_, select


def _satur(kolonna, teksts):
    """Reģistrnejutīga meklēšana, kas strādā gan Postgres, gan SQLite."""
    return func.lower(kolonna).contains(teksts.lower(), autoescape=True)

from sqlalchemy.orm import Session, joinedload

from .models import DarbaDevejs, Kategorija, Saglabata, Vakance


def meklet(db: Session, q: str = "", vieta: str = "", alga_no: float | None = None,
           kategorija_id: int | None = None, limit: int = 50, darba_devejs: str = ""):
    stmt = select(Vakance).options(joinedload(Vakance.kategorija), joinedload(Vakance.saglabata),
                                   joinedload(Vakance.darba_devejs))
    if darba_devejs:
        stmt = stmt.where(Vakance.darba_devejs_reg_nr.in_(
            select(DarbaDevejs.reg_nr).where(_satur(DarbaDevejs.nosaukums, darba_devejs))))
    if q:
        stmt = stmt.where(_satur(Vakance.nosaukums, q))
    if vieta:
        stmt = stmt.where(_satur(Vakance.vieta, vieta))
    if alga_no is not None:
        stmt = stmt.where(or_(Vakance.alga_lidz >= alga_no, Vakance.alga_no >= alga_no))
    if kategorija_id:
        stmt = stmt.where(Vakance.kategorija_id == kategorija_id)
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = db.scalars(stmt.order_by(Vakance.atjaunots.desc(), Vakance.id.desc()).limit(limit)).unique().all()
    return rows, total


def pec_kategorijas(db: Session, nosaukums: str, limit: int = 50):
    stmt = (select(Vakance).join(Kategorija).options(joinedload(Vakance.kategorija))
            .where(_satur(Kategorija.nosaukums, nosaukums)).limit(limit))
    return db.scalars(stmt).unique().all()


def pec_darba_deveja(db: Session, teksts: str, limit: int = 50):
    """Darba devēja vakances pēc nosaukuma daļas vai reģistrācijas numura."""
    teksts = teksts.strip()
    stmt = (select(Vakance).options(joinedload(Vakance.kategorija), joinedload(Vakance.darba_devejs))
            .where(Vakance.darba_devejs_reg_nr.in_(
                select(DarbaDevejs.reg_nr).where(
                    or_(DarbaDevejs.reg_nr == teksts, _satur(DarbaDevejs.nosaukums, teksts))))))
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    return db.scalars(stmt.order_by(Vakance.id).limit(limit)).unique().all(), total


def darba_deveji(db: Session):
    return db.scalars(select(DarbaDevejs).order_by(DarbaDevejs.nosaukums)).all()


def saglabatas(db: Session):
    stmt = (select(Saglabata).options(joinedload(Saglabata.vakance).joinedload(Vakance.kategorija),
                 joinedload(Saglabata.vakance).joinedload(Vakance.darba_devejs))
            .order_by(Saglabata.id))
    return db.scalars(stmt).unique().all()


def kategorijas(db: Session):
    return db.scalars(select(Kategorija).order_by(Kategorija.nosaukums)).all()
