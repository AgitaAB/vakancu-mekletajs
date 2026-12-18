# Tehniskais apraksts: Vakanču meklētājs

## 1. Mērķis
Tīmekļa lietotne un MCP serveris, kas strādā ar **vieniem un tiem pašiem datiem**: cilvēks vakances redz lapā,
Claude tās nolasa caur MCP rīkiem. Dati ir NVA atvērtie dati par vakancēm (data.gov.lv, CC0).

## 2. Uzbūves shēma
```
 Pārlūks (dators/telefons) ──HTTPS──┐
                                    ▼
                        ┌─────────────────────────┐        ┌───────────────────┐
 Claude (savienotājs) ─▶│ Render: FastAPI serviss │───SQL─▶│ Neon Postgres     │
        POST /mcp       │  ├─ lapa (Jinja2 HTML)  │        │ darba_devejs      │
                        │  ├─ MCP serveris (/mcp) │        │ kategorija        │
                        │  └─ app/queries.py      │        │ vakance           │
                        └─────────────────────────┘        │ saglabata_vakance │
                                                           └───────────────────┘
```
Lapa un MCP izmanto **vienu moduli `app/queries.py`**, tāpēc atbildes sakrīt. MCP rīki tikai lasa.

## 3. Datubāzes tabulas
| Tabula | Lauki | Saites |
|---|---|---|
| `darba_devejs` | `reg_nr` (PK), `nosaukums` | 1 → N `vakance` |
| `kategorija` | `id` (PK), `nosaukums` (unikāls) | 1 → N `vakance` |
| `vakance` | `id`, `nva_nr` (unikāls), `nosaukums`, `kategorija_id` (FK), `darba_devejs_reg_nr` (FK, drīkst būt tukšs), `alga_no`, `alga_lidz`, `slodze`, `vieta`, `pieteiksanas_termins`, `atjaunots`, `saite` | |
| `saglabata_vakance` | `id`, `vakance_id` (FK, unikāls), `piezime` | 1 → 1 `vakance` |

**Dzēšana:** `vakance → darba_devejs` un `vakance → kategorija` ir `ON DELETE RESTRICT` (darba devēju vai kategoriju,
uz ko atsaucas vakance, dzēst nevar). `saglabata_vakance → vakance` ir `ON DELETE CASCADE`
(izdzēšot vakanci, pazūd tās saglabājums). Ieraksti: 1093 vakances, 273 darba devēji, 20 kategorijas.

## 4. Dati un to avoti
- `data/vakances.csv`: NVA "Vakances" (CC0), ielādē `scripts/load_nva.py`.
- `data/darba_deveji.csv`: darba devēju nosaukumi pēc reģistrācijas numura no Uzņēmumu reģistra atvērtajiem datiem
  un Publisko personu un iestāžu saraksta (CC0), ģenerē `scripts/iegut_darba_devejus.py`. Nosaukums atrasts 271 no 273.
- Pirmajā startā ar tukšu datubāzi dati tiek ielādēti automātiski.

## 5. Datu pārbaude (serverī, `app/validation.py`)
Nosaukums 3–200 rakstzīmes; kategorija no saraksta; alga ir skaitlis un nav negatīva; "alga līdz" nav mazāka par "alga no";
termiņš formātā GGGG-MM-DD; vieta obligāta; darba devējs jāizvēlas no saraksta. Kļūdas tiek rādītas latviski.

## 6. MCP rīki (visi tikai lasa)
| Rīks | Kad lietot | Atgriež |
|---|---|---|
| `meklet_vakanci` | Meklēšana pēc atslēgvārda, vietas, minimālās algas, kategorijas, darba devēja | Vakanču sarakstu (līdz 25) un kopskaitu |
| `vakances_pec_darba_deveja` | Konkrēta uzņēmuma vai iestādes vakances (nosaukums vai reģ. nr.) | Darba devēja vakances |
| `saglabatas_vakances` | Lietotāja saglabātās vakances | Saglabāto sarakstu ar piezīmēm |

Ja nekas nav atrasts, rīks to pasaka ("Nekas nav atrasts ..."). Adrese: `https://vakancu-mekletajs.onrender.com/mcp`.

## 7. Palaišana lokāli
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
.venv\Scripts\python -m pytest
```
Bez `DATABASE_URL` tiek lietots lokāls SQLite. Meklēšana ir reģistrnejutīga arī latviešu burtiem abās datubāzēs.

## 8. Izvietošana (bezmaksas)
- **Render Free web service** no `render.yaml`: build `pip install -r requirements.txt`, start
  `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- **Neon Free Postgres**; savienojuma adrese tikai kā vides mainīgais `DATABASE_URL` Render panelī.
- Pie startā `app/migracija.py` vienreiz pievieno darba devēju tabulu un ārējo atslēgu esošai datubāzei.

## 9. Drošība
Paroļu un atslēgu repozitorijā nav (`.env` ir `.gitignore`, `.env.example` satur vietturi). Dati ir publiski atvērtie dati.
Commit autors ir GitHub noreply adrese.

## 10. Ierobežojumi
- Bezmaksas Render serviss aizmieg pēc 15 minūtēm un mostas apmēram minūti.
- Nav pieteikšanās: datus var pievienot, mainīt un saglabāt jebkurš, kam ir lapas adrese. Dzēšana lapā nav pieejama.
- NVA datos daļai vakanču "alga" ir stundas likme (piem. 8.77 EUR), nevis mēnešalga.
- NVA fails atjaunojas katru dienu, bet lietotne to ielādē tikai pirmajā startā (dati ir momentuzņēmums no 17.12.2026).
- MCP rīks atgriež ne vairāk kā 25 vakances vienā atbildē.
- Darba devēja nosaukums nav atrasts diviem no 273 darba devējiem.
