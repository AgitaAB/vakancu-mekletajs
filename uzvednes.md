# Uzvedņu žurnāls

Kods rakstīts ar MI aģentu (Claude Code, Claude Sonnet 5.5). Es izvēlējos tēmu, lēmumus, pārbaudīju rezultātu
(testi, lapa, Claude čats) un labojumus. Parauga projektu "Plaukts" neizmantoju.

## 1. posms: plānošana un pieteikums
- **Uzvedne:** "7. Vakanču meklētājs. Uztaisi plānu step by step, lai šo paveiktu, un pēc tam sāksim strādāt" (kopā ar darba prasību PDF).
- **Uzvedne:** "Aizpildi tabulas arī" (T1, T2, T3 melnraksts).
- **Uzvedne:** "Visam jābūt ar bezmaksas rīkiem (izņemot Claude Pro). Atjauno plānu un sāksim darbu."
  Rezultāts: Neon Free Postgres Render Postgres vietā, jo Render bezmaksas datubāze beidzas pēc 30 dienām.

## 2. posms: dati, datubāze, lapa
- **Uzvedne:** "Jā, lejupielādē" (atļauja lejupielādēt NVA CSV, 1093 vakances, CC0).
- MI izveidoja tabulas, ielādes skriptu, vaicājumus, lapu (saraksts, skats, forma), datu pārbaudi un testus.

## 3. posms: drošība
- **Uzvedne:** "Galvenais nenopublicē GitHub atslēgas un paroles un citus sensitīvus datus".
  MI pārmeklēja kodu un git vēsturi. Atrada manu e-pastu commit autora laukā.
- **Uzvedne:** "GitHub AgitaAB man ir vārds". Vēsture pārrakstīta uz GitHub noreply adresi.

## 4. posms: publicēšana un MCP
- **Uzvedne:** "Jā, turpinām", tad repozitorija adrese un Render/Neon iestatīšana. (Neon savienojuma adresi ar paroli
  nejauši ielīmēju čatā, nevis tikai Render. Repozitorijā to nav. Paroli pēc darba nomainu Neon panelī.)
- **Uzvedne:** "Mēģināju pievienot connectors" ar kļūdas tekstu → labojums, "Izdevās".
- **Uzvedne:** "Nevaru otro jautājumu izpildīt, jo nav pielikts darba devēja nosaukums datos. Vari to pievienot?"
  → darba devēju tabula no atvērtajiem datiem un rīka parametrs pēc nosaukuma.
- **Uzvedne:** "Kāpēc meklē pēc reģistrācijas nr. jaunā čatā? Vajag pēc darba devēja nosaukuma, ne?"
  → savienotāja atsvaidzināšana.
- **Uzvedne:** "Ekrānuzņēmumi pievienoti, viss sakrīt."

## 5. posms: apraksti
- Tehniskais apraksts, lietotāja pamācība, šis žurnāls, prezentācija un arhīvs ar MI palīdzību; saturu pārbaudīju pret lapu un kodu.

## MI kļūdas
| Nr. | Kas bija nepareizi | Kā pamanīju | Kā izlaboju |
|---|---|---|---|
| 1 | MI uzstādīja jaunāko `mcp` bibliotēku (2.x), kur `FastMCP` ir pārdēvēts, un kods nestrādāja | Importa kļūda palaižot pārbaudi lokāli | Piesprauda `mcp<2` failā `requirements.txt` |
| 2 | Meklēšana ar `ILIKE`/`lower()` SQLite datubāzē neatrada "skolotāj", jo NVA nosaukumi ir ar lielajiem burtiem (Ā, Ē) | Pārbaude lokāli atgrieza 0 rezultātu, lai gan dati ir | Pievienota Unicode `lower` funkcija SQLite un vienota `_satur()` meklēšana abām datubāzēm; pievienoti testi |
| 3 | MI iestatīja MCP adresi tā, ka `/mcp` bez slīpsvītras pārsūtīja (307) uz `/mcp/`, un Claude savienotāju nepievienoja ("Couldn't find an MCP server") | Claude parādīja kļūdu, kaut servera tiešie pieprasījumi (`curl`) strādāja | MCP tagad atbild tieši uz `/mcp` un `/mcp/`; testi pārbauda abus |
| 4 | MI plānoja otro tabulu kā darba devējus, bet NVA failā ir tikai reģistrācijas numurs, un T2 jautājums pēc numura nav cilvēkam saprotams | Nespēju noformulēt T2 2. jautājumu no lapas | Nosaukumi no Uzņēmumu reģistra un publisko personu saraksta (271/273), jauna tabula `darba_devejs` ar ārējo atslēgu |
| 5 | MI Git commit autoram izmantoja manu personīgo e-pastu | Pārbaudot sensitīvos datus (mana prasība) | Vēsture pārrakstīta uz GitHub noreply adresi pirms publicēšanas |
| 6 | MI vienā brīdī pārbaudē secināja, ka meklēšana pēc "Rīga" neatgriež rezultātus; tā bija kļūda `curl` kodējumā, nevis lietotnē | Ar pareizi kodētu pieprasījumu tas pats atgrieza 499 vakances | Lietotnē nekas nav mainīts; pārbaudes veic ar UTF-8 kodējumu |
