# Lietotāja pamācība

## A. Lapas lietošana
Adrese: https://vakancu-mekletajs.onrender.com (der datorā un telefonā).
1. **Meklēšana:** sarakstā aizpildi atslēgvārdu, vietu, algu no, darba devēju vai kategoriju un spied "Meklēt".
2. **Skatīšana:** spied uz vakances nosaukuma, lai redzētu detaļas un saiti uz NVA sludinājumu.
3. **Saglabāšana:** vakances skatā spied "★ Saglabāt vakanci" (piezīme nav obligāta). Visas saglabātās: sadaļa "Saglabātās".
4. **Jauna vakance:** "+ Jauna vakance", aizpildi formu un spied "Saglabāt". Ja dati nav derīgi, redzēsi sarkanu paziņojumu ar labojamiem laukiem.
5. **Labošana:** vakances skatā spied "Labot".

## B. MCP servera pievienošana Claude (pa soļiem)
1. Atver Claude (claude.ai vai lietotne) un ielogojies.
2. Atver **Settings → Connectors → Add custom connector**.
3. Laukā **Server URL** ievadi `https://vakancu-mekletajs.onrender.com/mcp` un spied **Add**.
4. Jaunā čatā spied **+** un ieslēdz savienotāju **Vakanču meklētājs**.
5. Uzdod jautājumu, piemēram: "Kādas vakances ir Jūrmalā ar algu no 1000 EUR?", "Kādas vakances piedāvā Vaivari?",
   "Kuras vakances esmu saglabājis?". Claude izsauks rīku un atbildēs pēc lapas datiem.

## C. Ko darīt kļūdu gadījumā
| Problēma | Risinājums |
|---|---|
| Lapa vai savienotājs neatbild | Bezmaksas serviss aizmidzis. Atver `/health`, uzgaidi ~1 minūti un mēģini vēlreiz |
| "Couldn't find an MCP server at this URL" | Pārbaudi adresi (`.../mcp`), uzgaidi, kamēr serviss pamostas, mēģini ar slīpsvītru beigās |
| Claude neizsauc rīku | Pārbaudi, vai savienotājs čatā ir ieslēgts, un sāc jaunu čatu |
| Claude liek reģistrācijas numuru, nevis nosaukumu | Atvieno un pievieno savienotāju no jauna, lai ielādējas jaunākais rīku apraksts |
| "Nekas nav atrasts" | Pamēģini īsāku atslēgvārdu vai citu vietas rakstību (piem. "Rīga", nevis "Rīgas") |
| Forma neļauj saglabāt | Izlabo sarkanajā paziņojumā minētos laukus |

## D. Palaišana lokāli
Sk. `README.md`.
