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
            f"darba devēja reģ. nr. {v.darba_devejs_reg_nr or '—'} | termiņš {v.pieteiksanas_termins or '—'}")


@mcp.tool()
def meklet_vakanci(atslegvards: str = "", vieta: str = "", alga_no: float | None = None,
                   kategorija: str = "", limits: int = 10) -> str:
    """Meklē atvērtās vakances. Lieto, kad lietotājs jautā par darba piedāvājumiem pēc profesijas
    (atslēgvārds), pilsētas vai adreses (vieta), minimālās algas EUR (alga_no) vai nozares
    (kategorija, piem. 'Izglītība'). Visi parametri nav obligāti. Tikai lasa datus."""
    limits = max(1, min(limits, 25))
    with SessionLocal() as db:
        kat_id = None
        if kategorija:
            kat = [k for k in queries.kategorijas(db) if kategorija.lower() in k.nosaukums.lower()]
            if not kat:
                return f"Kategorija '{kategorija}' nav atrasta. Pieejamās: " + "; ".join(
                    k.nosaukums for k in queries.kategorijas(db))
            kat_id = kat[0].id
        rows, total = queries.meklet(db, atslegvards, vieta, alga_no, kat_id, limits)
        if not rows:
            return "Nekas nav atrasts pēc norādītajiem kritērijiem."
        return f"Atrastas {total} vakances (rādu {len(rows)}):\n" + "\n".join(_rinda(v) for v in rows)


@mcp.tool()
def vakances_pec_darba_deveja(registracijas_numurs: str, limits: int = 10) -> str:
    """Atrod visas vakances, ko publicējis konkrēts darba devējs pēc tā reģistrācijas numura
    (NVA datos darba devējs ir identificēts tikai ar numuru). Lieto, kad jau zināms darba devējs,
    piemēram, no iepriekšējās meklēšanas. Tikai lasa datus."""
    with SessionLocal() as db:
        rows = queries.pec_darba_deveja(db, registracijas_numurs.strip(), max(1, min(limits, 25)))
        if not rows:
            return f"Darba devējam ar reģ. nr. {registracijas_numurs} vakances nav atrastas."
        return f"Darba devēja {registracijas_numurs} vakances ({len(rows)}):\n" + "\n".join(_rinda(v) for v in rows)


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
