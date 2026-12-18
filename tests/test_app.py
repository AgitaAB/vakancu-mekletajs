import os

os.environ["DATABASE_URL"] = "sqlite:///test_vakances.sqlite3"

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app
from scripts.load_nva import main as ieladet


@pytest.fixture(scope="module")
def c():
    Base.metadata.drop_all(engine)
    ieladet()
    with TestClient(app) as client:
        yield client
    engine.dispose()
    os.remove("test_vakances.sqlite3")


def test_saraksts_un_meklesana(c):
    assert c.get("/").status_code == 200
    assert "skolotāj" in c.get("/?q=SKOLOTĀJ").text.lower()


def test_nekas_nav_atrasts(c):
    assert "Nekas nav atrasts" in c.get("/?q=zzzzzz").text


def test_nederiga_ievade_tiek_noraidita(c):
    r = c.post("/vakance/jauna", data={"nosaukums": "ab", "kategorija_id": "", "vieta": ""})
    assert r.status_code == 422 and "vismaz 3 rakstzīmēm" in r.text


def test_alga_lidz_mazaka_par_no(c):
    r = c.post("/vakance/jauna", data={"nosaukums": "Testētājs", "kategorija_id": "1",
                                       "alga_no": "2000", "alga_lidz": "1000", "vieta": "Rīga"})
    assert r.status_code == 422 and "mazāka par algu no" in r.text


def test_pievienosana_un_saglabasana(c):
    r = c.post("/vakance/jauna", data={"nosaukums": "Testētājs", "kategorija_id": "1", "vieta": "Rīga"},
               follow_redirects=False)
    assert r.status_code == 303
    vid = r.headers["location"].rsplit("/", 1)[1]
    c.post(f"/vakance/{vid}/saglabat", data={"piezime": "tests"})
    assert "Testētājs" in c.get("/saglabatas").text


def test_mcp_nekas_nav_atrasts(c):
    h = {"Accept": "application/json, text/event-stream"}
    r = c.post("/mcp/", headers=h, json={"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "meklet_vakanci", "arguments": {"atslegvards": "zzzzzz"}}})
    assert "Nekas nav atrasts" in r.text


def test_darba_devejs_nosaukums_lapa(c):
    assert "Latvijas dzelzceļš" in c.get("/?darba_devejs=dzelzce").text


def test_nederigs_darba_devejs_forma(c):
    r = c.post("/vakance/jauna", data={"nosaukums": "Testētājs", "kategorija_id": "1",
                                       "vieta": "Rīga", "darba_devejs_reg_nr": "123"})
    assert r.status_code == 422 and "darba devēju no saraksta" in r.text


def test_mcp_pec_darba_devēja_nosaukuma(c):
    h = {"Accept": "application/json, text/event-stream"}
    r = c.post("/mcp/", headers=h, json={"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "vakances_pec_darba_deveja", "arguments": {"darba_devejs": "dzelzceļš"}}})
    assert "Latvijas dzelzceļš" in r.text
