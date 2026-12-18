"""Starta sagatavošana: darba devēju tabula un (Postgres) ārējās atslēgas pievienošana vecai shēmai."""
from sqlalchemy import inspect, text

from .db import SessionLocal, engine


def sagatavot(csv_cels: str):
    from scripts.load_nva import ieladet_darba_devejus

    with SessionLocal() as db:
        ieladet_darba_devejus(db, csv_cels)
    if engine.dialect.name != "postgresql":
        return
    fk = inspect(engine).get_foreign_keys("vakance")
    if any(x["referred_table"] == "darba_devejs" for x in fk):
        return
    try:
      with engine.begin() as c:  # vienreizēja pāreja no vecās shēmas (teksta lauks bez saites)
          c.execute(text("UPDATE vakance SET darba_devejs_reg_nr = NULL WHERE darba_devejs_reg_nr = ''"))
          c.execute(text("ALTER TABLE vakance ALTER COLUMN darba_devejs_reg_nr DROP NOT NULL"))
          c.execute(text("ALTER TABLE vakance ADD CONSTRAINT fk_vakance_darba_devejs "
                         "FOREIGN KEY (darba_devejs_reg_nr) REFERENCES darba_devejs (reg_nr) ON DELETE RESTRICT"))
    except Exception as e:  # lapa turpina strādāt arī bez ierobežojuma
        print("Brīdinājums: ārējo atslēgu nevarēja pievienot:", e)
