"""Ielādē NVA vakanču CSV (data.gov.lv, CC0) datubāzē. Palaist: python -m scripts.load_nva [fails]"""
import csv
import sys
from datetime import date

from sqlalchemy import select

from app.db import SessionLocal, init_db
from app.models import DarbaDevejs, Kategorija, Vakance


def num(s):
    try:
        return float(s) if s not in ("", None) else None
    except ValueError:
        return None


def dat(s):
    try:
        return date.fromisoformat(s) if s else None
    except ValueError:
        return None


def ieladet_darba_devejus(db, path="data/darba_deveji.csv"):
    """Pievieno trūkstošos darba devējus (nosaukumi no atvērtajiem datiem, sk. iegut_darba_devejus.py)."""
    esosie = set(db.scalars(select(DarbaDevejs.reg_nr)))
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["reg_nr"] not in esosie:
                db.add(DarbaDevejs(reg_nr=r["reg_nr"], nosaukums=r["nosaukums"][:300]))
    db.commit()


def main(path="data/vakances.csv"):
    init_db()
    with open(path, encoding="utf-8-sig", newline="") as f, SessionLocal() as db:
        ieladet_darba_devejus(db, str(__import__("pathlib").Path(path).with_name("darba_deveji.csv")))
        kats = {k.nosaukums: k for k in db.scalars(select(Kategorija))}
        esosie = set(db.scalars(select(Vakance.nva_nr)))
        jauni = 0
        for r in csv.DictReader(f):
            if r["Vakances_Nr"] in esosie:
                continue
            nos = r["Vakances_kategorija"] or "Cita"
            if nos not in kats:
                kats[nos] = Kategorija(nosaukums=nos)
                db.add(kats[nos])
                db.flush()
            db.add(Vakance(
                nva_nr=r["Vakances_Nr"], nosaukums=r["Vakances_nosaukums"][:200],
                kategorija_id=kats[nos].id, darba_devejs_reg_nr=r["Iestades_registracijas_numurs"] or None,
                alga_no=num(r["Alga_no"]), alga_lidz=num(r["Alga_lidz"]),
                slodze=r["Slodzes_tips"], vieta=r["Vieta"][:200],
                pieteiksanas_termins=dat(r["Pieteiksanas_termins"]),
                atjaunots=dat(r["Aktualizacijas_datums"]),
                saite=r["Vakances_paplasinats_apraksts"][:300]))
            jauni += 1
        db.commit()
    print(f"Pievienotas {jauni} vakances")


if __name__ == "__main__":
    main(*sys.argv[1:])
