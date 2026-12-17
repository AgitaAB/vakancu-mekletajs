# Darba plāns (tikai bezmaksas rīki)

Izņemot Claude Pro abonementu, viss ir bezmaksas.

| Vajadzība | Rīks | Piezīme |
|---|---|---|
| Kods un vēsture | GitHub Free | Vismaz 8 commit |
| Lapa un MCP serveris | Render Free web service (Python/FastAPI) | Aizmieg pēc 15 min, atmošanās ~1 min |
| Datubāze | **Neon Free Postgres** | Neizbeidzas pēc 30 dienām kā Render Postgres, dati saglabājas |
| Dati | NVA "Vakances" CSV (data.gov.lv, CC0) | Atjaunojas katru dienu |
| MCP pārbaude | Claude Pro (viens pielāgots savienotājs) | Pārbaude arī ar Python MCP klientu |
| Prezentācija | HTML slaidi | Bez PowerPoint |

## Posmi
1. Pamats: repo, `.gitignore`, `.env.example`, README.
2. Dati: NVA CSV, izpēte, tabulas `darba_devejs`, `vakance`, `saglabata_vakance`, ielāde.
3. Lapa: saraksts ar meklēšanu, vienas vakances skats, forma, datu pārbaude.
4. Publicēšana: Neon + Render, pārstartēšanas tests.
5. MCP: `meklet_vakanci`, `vakances_pec_darba_devēja`, `saglabatas_vakances`, T2 un ekrānuzņēmumi.
6. Apraksti, uzvedņu žurnāls, prezentācija, ZIP, T3.
