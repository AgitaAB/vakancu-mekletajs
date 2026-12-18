# Vakanču meklētājs

Tīmekļa lietotne un MCP serveris, kas strādā ar vieniem un tiem pašiem datiem:
NVA vakances ([data.gov.lv](https://data.gov.lv/dati/eng/dataset/vakances), CC0); darba devēju nosaukumi no Uzņēmumu reģistra un publisko personu saraksta (CC0, `scripts/iegut_darba_devejus.py`).
Cilvēks datus redz lapā, Claude tos nolasa caur MCP (tikai lasīšana).

## Palaišana lokāli
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```
Bez `DATABASE_URL` tiek izmantots lokāls SQLite fails. Pirmajā startā dati tiek ielādēti automātiski
no `data/vakances.csv`. Lapa: http://127.0.0.1:8000, MCP: http://127.0.0.1:8000/mcp/

Testi: `.venv\Scripts\python -m pytest`

## Izvietošana (bezmaksas)
- **Datubāze:** Neon Free Postgres. Savienojuma adrese tiek ievadīta tikai kā Render vides mainīgais
  `DATABASE_URL` (nekad kodā vai Git). Paraugs: `.env.example`.
- **Serviss:** Render Free web service no `render.yaml`. Bezmaksas serviss aizmieg pēc 15 min un
  mostas apmēram minūti.

## MCP rīki (tikai lasa)
`meklet_vakanci`, `vakances_pec_darba_deveja`, `saglabatas_vakances`.
Pievienošana Claude: pielāgots savienotājs ar adresi `https://<serviss>.onrender.com/mcp`.

## Drošība
Repozitorijā nav paroļu un atslēgu; dati ir publiski atvērtie dati. `.env` ir `.gitignore`.
Lapai nav pieteikšanās, tāpēc datus var mainīt jebkurš, kam ir adrese.
