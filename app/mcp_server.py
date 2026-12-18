"""MCP serveris: tikai LASĪŠANAS rīki. Dati ir tie paši, ko rāda lapa (app.queries)."""
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from . import queries
from .db import SessionLocal

mcp = FastMCP(
    "Vakanču meklētājs",
    streamable_http_path="/mcp",
    stateless_http=True,
    transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
)


def _rinda(v) -> str:
    alga = ""
    if v.alga_no is not None or v.alga_lidz is not None:
        alga = f", alga {v.alga_no or '?'}–{v.alga_lidz or '?'} EUR"
    return (f"#{v.id} {v.nosaukums} | {v.kategorija.nosaukums} | {v.vieta}{alga} | "
            f"darba devējs: {v.darba_devejs.nosaukums if v.darba_devejs else '—'} | termiņš {v.pieteiksanas_termins or '—'}")


@mcp.tool()
def meklet_vakanci(atslegvards: str = "", vieta: str = "", alga_no: float | None = None,
                   kategorija: str = "", darba_devejs: str = "", limits: int = 10) -> str:
    """Meklē atvērtās vakances. Lieto, kad lietotājs jautā par darba piedāvājumiem pēc profesijas
    (atslēgvārds), pilsētas vai adreses (vieta), minimālās algas EUR (alga_no) vai nozares
    (kategorija, piem. 'Izglītība') vai darba devēja nosaukuma daļas (darba_devejs). Visi parametri nav obligāti. Tikai lasa datus."""
    limits = max(1, min(limits, 25))
    with SessionLocal() as db:
        kat_id = None
        if kategorija:
            kat = [k for k in queries.kategorijas(db) if kategorija.lower() in k.nosaukums.lower()]
            if not kat:
                return f"Kategorija '{kategorija}' nav atrasta. Pieejamās: " + "; ".join(
                    k.nosaukums for k in queries.kategorijas(db))
            kat_id = kat[0].id
        rows, total = queries.meklet(db, atslegvards, vieta, alga_no, kat_id, limits, darba_devejs)
        if not rows:
            return "Nekas nav atrasts pēc norādītajiem kritērijiem."
        return f"Atrastas {total} vakances (rādu {len(rows)}):\n" + "\n".join(_rinda(v) for v in rows)


@mcp.tool()
def vakances_pec_darba_deveja(darba_devejs: str, limits: int = 10) -> str:
    """Atrod visas konkrēta darba devēja vakances. Norādi darba devēja nosaukumu vai tā daļu
    (piem. 'Rīgas Stradiņa universitāte', 'slimnīca') vai reģistrācijas numuru. Lieto, kad lietotājs
    jautā, kādas vakances piedāvā kāds uzņēmums vai iestāde. Tikai lasa datus."""
    with SessionLocal() as db:
        rows, total = queries.pec_darba_deveja(db, darba_devejs, max(1, min(limits, 25)))
        if not rows:
            return f"Darba devējam '{darba_devejs}' vakances nav atrastas."
        return f"Darba devēja '{darba_devejs}' vakances: atrastas {total} (rādu {len(rows)}):\n" + "\n".join(_rinda(v) for v in rows)


@mcp.tool()
def saglabatas_vakances() -> str:
    """Parāda vakances, ko lietotājs lapā ir atzīmējis kā saglabātas (ar piezīmēm).
    Lieto, kad jautā 'kuras vakances esmu saglabājis' vai 'kas ir manā sarakstā'. Tikai lasa datus."""
    with SessionLocal() as db:
        rows = queries.saglabatas(db)
        if not rows:
            return "Saglabātu vakanču nav."
        return f"Saglabātas {len(rows)} vakances:\n" + "\n".join(
            _rinda(s.vakance) + (f" | piezīme: {s.piezime}" if s.piezime else "") for s in rows)
