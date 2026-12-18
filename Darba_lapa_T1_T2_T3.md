# Darba lapa: Vakanču meklētājs (V10)

Melnraksts. Vietas `[...]` jāaizpilda, kad būs zināmi dati, adreses un rezultāti.

## T1. Pieteikums (K1)

| Jautājums | Mana atbilde |
|---|---|
| Vārds, uzvārds | [Vārds, uzvārds] |
| Tēma un kam lietotne palīdzēs | 7. Vakanču meklētājs. Palīdz darba meklētājiem ātri atrast atvērtās vakances pēc atslēgvārda, pilsētas un algas, apskatīt vienas vakances detaļas un saglabāt interesējošās. Dati: NVA vakanču atvērtie dati un darba devēju nosaukumi no Uzņēmumu reģistra un publisko personu saraksta (visi CC0, data.gov.lv). |
| Divas tabulas un kā tās ir saistītas | `darba_devejs` (reg_nr, nosaukums) un `vakance` (nosaukums, kategorija, alga_no, alga_lidz, vieta, termiņš, `darba_devejs_reg_nr`). Saite viens pret daudziem: viens darba devējs ir daudzās vakancēs (`vakance.darba_devejs_reg_nr` → `darba_devejs.reg_nr`, `ON DELETE RESTRICT`, tāpēc darba devēju ar vakancēm dzēst nevar). Papildus `kategorija` (nozare) un `saglabata_vakance` (saglabātās vakances). |
| Trīs jautājumi, uz kuriem atbildēs Claude | 1) Kādas vakances ir Rīgā ar algu no 1500 EUR? 2) Kādas vakances piedāvā Latvijas dzelzceļš? 3) Kuras vakances esmu saglabājis? |
| MCP rīki: nosaukums un ko katrs atgriež | `meklet_vakanci` atgriež vakances pēc atslēgvārda, pilsētas, algas. `vakances_pec_darba_deveja` atgriež darba devēja (pēc nosaukuma vai reģ. nr.) vakances. `saglabatas_vakances` atgriež saglabāto vakanču sarakstu. Visi tikai lasa; ja nekas nav atrasts, to pasaka. |
| Kur publicēšu lapu, datus un MCP serveri | Lapa un MCP serveris: viens Python (FastAPI) serviss uz Render. Dati: Render Postgres. Kods: GitHub. |
| (brīva rinda) | Ierobežojums: bez pieteikšanās datus var mainīt jebkurš, kam ir lapas adrese. |

## T2. MCP servera pārbaude (V4)

Gaidāmās atbildes jānolasa lapā, pirms jautā Claude. Faili: `docs/ekranuznemumi/1.png` līdz `5.png`.

| Nr. | Jautājums Claude | Gaidāmā atbilde no lapas | Izsauktais rīks | Sakrīt (jā/nē) |
|---|---|---|---|---|
| 1 | Kādas vakances ir [pilsēta] ar algu no [summa] EUR? | [saraksts no lapas] | `meklet_vakanci` | [ ] |
| 2 | Kādas vakances piedāvā [uzņēmums]? | [saraksts no lapas] | `vakances_pec_darba_deveja` | [ ] |
| 3 | Kuras vakances esmu saglabājis? | [saraksts no lapas] | `saglabatas_vakances` | [ ] |
| 4 | Tas pats, kas 1. rindā, pēc datu maiņas lapā: | [atjaunota atbilde, piem. pievienota vai mainīta vakance] | `meklet_vakanci` | [ ] |
| 5 | Kādas vakances ir [pilsēta, kuras datos nav]? | Claude pasaka, ka tas nav atrasts | `meklet_vakanci` | [ ] |

## T3. Iesniegšanas lapa

| Nr. | Vienums | Saite vai faila nosaukums | Pārbaudīju |
|---|---|---|---|
| V1 | Publicētās lapas adrese | [https://....onrender.com] | [ ] |
| V2 | GitHub repozitorija saite | [https://github.com/.../...] | [ ] |
| V3 | MCP servera adrese | [https://....onrender.com/mcp] | [ ] |
| V4 | MCP pārbaudes ekrānuzņēmumi | docs/ekranuznemumi/1.png – 5.png | [ ] |
| V5 | Tehniskais apraksts | docs/TEHNISKAIS_APRAKSTS.md | [ ] |
| V6 | Lietotāja pamācība | docs/LIETOTAJA_PAMACIBA.md | [ ] |
| V7 | Uzvedņu žurnāls | uzvednes.md | [ ] |
| V8 | Prezentācija | [prezentacija.pdf] | [ ] |
| V9 | Projekta arhīvs (ZIP) | – (Uzvards_Vards_noslegums.zip) | [ ] |
| V10 | Šī darba lapa ar T1, T2 un T3 | Darba_lapa_T1_T2_T3.md | [ ] |

Ar parakstu apliecinu, ka darbu izstrādāju pats ar MI palīdzību, kas aprakstīta uzvedņu žurnālā, un spēju izskaidrot tā darbību.

Datums un paraksts: ______________________
