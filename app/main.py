import contextlib
from datetime import date
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import queries
from .db import SessionLocal, init_db
from .migracija import sagatavot
from .mcp_server import mcp
from .models import Saglabata, Vakance
from .validation import parbaudit_vakanci

BAZE = Path(__file__).parent


def ieladet_ja_tuksa():
    """Pirmajā startā (tukša datubāze) ielādē NVA datus no data/vakances.csv."""
    with SessionLocal() as db:
        if db.scalar(select(func.count(Vakance.id))) == 0:
            from scripts.load_nva import main as ieladet
            ieladet(str(BAZE.parent / "data" / "vakances.csv"))
templates = Jinja2Templates(directory=BAZE / "templates")


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    sagatavot(str(BAZE.parent / "data" / "darba_deveji.csv"))
    ieladet_ja_tuksa()
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="Vakanču meklētājs", lifespan=lifespan)


def get_db():
    with SessionLocal() as db:
        yield db


@app.get("/")
def saraksts(request: Request, q: str = "", vieta: str = "", alga_no: str = "",
             kategorija_id: str = "", darba_devejs: str = "", db: Session = Depends(get_db)):
    try:
        alga = float(alga_no.replace(",", ".")) if alga_no.strip() else None
    except ValueError:
        alga = None
    kat = int(kategorija_id) if kategorija_id.isdigit() else None
    rows, total = queries.meklet(db, q, vieta, alga, kat, 100, darba_devejs)
    return templates.TemplateResponse(request, "saraksts.html", dict(
        rows=rows, total=total, q=q, vieta=vieta, darba_devejs=darba_devejs, alga_no=alga_no, kategorija_id=kat,
        kategorijas=queries.kategorijas(db)))


@app.get("/vakance/jauna")
def jauna_forma(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "forma.html", dict(
        v=None, f={}, kl=[], kategorijas=queries.kategorijas(db), deveji=queries.darba_deveji(db)))


@app.post("/vakance/jauna")
def jauna_saglabat(request: Request, nosaukums: str = Form(""), kategorija_id: str = Form(""),
                   alga_no: str = Form(""), alga_lidz: str = Form(""), vieta: str = Form(""),
                   slodze: str = Form(""), pieteiksanas_termins: str = Form(""),
                   darba_devejs_reg_nr: str = Form(""), db: Session = Depends(get_db)):
    f = locals().copy()
    kats = queries.kategorijas(db)
    deveji = queries.darba_deveji(db)
    dati, kl = parbaudit_vakanci(f, {k.id for k in kats}, {d.reg_nr for d in deveji})
    if kl:
        return templates.TemplateResponse(request, "forma.html", dict(
            v=None, f=f, kl=kl, kategorijas=kats, deveji=deveji), status_code=422)
    v = Vakance(nva_nr=f"LOK-{db.scalar(select(func.count(Vakance.id))) + 1}-{date.today():%y%m%d}",
                atjaunots=date.today(), **dati)
    db.add(v)
    db.commit()
    return RedirectResponse(f"/vakance/{v.id}", status_code=303)


@app.get("/vakance/{vid}")
def skats(vid: int, request: Request, db: Session = Depends(get_db)):
    v = db.get(Vakance, vid)
    if not v:
        raise HTTPException(404, "Vakance nav atrasta")
    return templates.TemplateResponse(request, "vakance.html", dict(v=v))


@app.get("/vakance/{vid}/labot")
def labot_forma(vid: int, request: Request, db: Session = Depends(get_db)):
    v = db.get(Vakance, vid)
    if not v:
        raise HTTPException(404, "Vakance nav atrasta")
    return templates.TemplateResponse(request, "forma.html", dict(
        v=v, f=dict(nosaukums=v.nosaukums, kategorija_id=v.kategorija_id, alga_no=v.alga_no or "",
                    alga_lidz=v.alga_lidz or "", vieta=v.vieta, slodze=v.slodze,
                    pieteiksanas_termins=v.pieteiksanas_termins or "",
                    darba_devejs_reg_nr=v.darba_devejs_reg_nr or ""),
        kl=[], kategorijas=queries.kategorijas(db), deveji=queries.darba_deveji(db)))


@app.post("/vakance/{vid}/labot")
def labot_saglabat(vid: int, request: Request, nosaukums: str = Form(""), kategorija_id: str = Form(""),
                   alga_no: str = Form(""), alga_lidz: str = Form(""), vieta: str = Form(""),
                   slodze: str = Form(""), pieteiksanas_termins: str = Form(""),
                   darba_devejs_reg_nr: str = Form(""), db: Session = Depends(get_db)):
    v = db.get(Vakance, vid)
    if not v:
        raise HTTPException(404, "Vakance nav atrasta")
    f = {k: val for k, val in locals().items() if k not in ("vid", "request", "db", "v")}
    kats = queries.kategorijas(db)
    deveji = queries.darba_deveji(db)
    dati, kl = parbaudit_vakanci(f, {k.id for k in kats}, {d.reg_nr for d in deveji})
    if kl:
        return templates.TemplateResponse(request, "forma.html", dict(
            v=v, f=f, kl=kl, kategorijas=kats, deveji=deveji), status_code=422)
    for k, val in dati.items():
        setattr(v, k, val)
    v.atjaunots = date.today()
    db.commit()
    return RedirectResponse(f"/vakance/{v.id}", status_code=303)


@app.post("/vakance/{vid}/saglabat")
def saglabat(vid: int, piezime: str = Form(""), db: Session = Depends(get_db)):
    v = db.get(Vakance, vid)
    if not v:
        raise HTTPException(404, "Vakance nav atrasta")
    if v.saglabata:
        v.saglabata.piezime = piezime.strip()[:500]
    else:
        db.add(Saglabata(vakance_id=v.id, piezime=piezime.strip()[:500]))
    db.commit()
    return RedirectResponse(f"/vakance/{vid}", status_code=303)


@app.post("/vakance/{vid}/nesaglabat")
def nesaglabat(vid: int, db: Session = Depends(get_db)):
    v = db.get(Vakance, vid)
    if v and v.saglabata:
        db.delete(v.saglabata)
        db.commit()
    return RedirectResponse(f"/vakance/{vid}", status_code=303)


@app.get("/saglabatas")
def saglabatas_lapa(request: Request, db: Session = Depends(get_db)):
    return templates.TemplateResponse(request, "saglabatas.html", dict(rows=queries.saglabatas(db)))


@app.get("/health")
def health():
    return {"ok": True}


# MCP serveris atbild tieši gan uz /mcp, gan uz /mcp/ (bez pārsūtīšanas, ko daži klienti neizseko).
# Jāpievieno pēc visiem pārējiem maršrutiem.
app.mount("/", mcp.streamable_http_app())


class _MCPSlipsvitra:
    def __init__(self, app):
        self.inner = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] == "/mcp/":
            scope = {**scope, "path": "/mcp", "raw_path": b"/mcp"}
        await self.inner(scope, receive, send)


app.add_middleware(_MCPSlipsvitra)
