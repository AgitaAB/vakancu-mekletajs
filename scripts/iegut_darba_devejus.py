"""Vienreiz palaižams: no Uzņēmumu reģistra atvērtajiem datiem (CC0, data.gov.lv) iegūst nosaukumus
tiem darba devēju reģ. numuriem, kas ir vakanču failā. Rezultāts: data/darba_deveji.csv"""
import csv
import json
import urllib.parse
import urllib.request

API = "https://data.gov.lv/dati/api/3/action/datastore_search"
# (resursa id, reģ. numura lauks, nosaukuma lauks). Visi CC0, data.gov.lv.
AVOTI = [
    ("25e80bf3-f107-4ab4-89ef-251b5b9374e9", "regcode", "name"),  # Uzņēmumu reģistrs
    ("190ba502-08d1-4c4c-b1b9-b58299bf9a9f", "registrationNumber", "name"),  # Publisko personu un iestāžu saraksts
    ("090df3ca-0873-42d8-b375-1a2454700a13", "delegatedEntityRegistrationNumber", "delegatedEntityName"),
]


def main():
    with open("data/vakances.csv", encoding="utf-8-sig", newline="") as f:
        numuri = sorted({r["Iestades_registracijas_numurs"] for r in csv.DictReader(f) if r["Iestades_registracijas_numurs"]})
    nosaukumi = {}
    for res, lauks_nr, lauks_nos in AVOTI:
        truksst = [n for n in numuri if n not in nosaukumi]
        for i in range(0, len(truksst), 40):
            filtri = json.dumps({lauks_nr: [int(x) for x in truksst[i:i + 40]]})
            url = (f"{API}?resource_id={res}&limit=500&fields={lauks_nr},{lauks_nos}"
                   f"&filters={urllib.parse.quote(filtri)}")
            with urllib.request.urlopen(url, timeout=60) as r:
                for rec in json.load(r)["result"]["records"]:
                    if rec[lauks_nos]:
                        nosaukumi.setdefault(str(rec[lauks_nr]), rec[lauks_nos])
    with open("data/darba_deveji.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["reg_nr", "nosaukums"])
        for n in numuri:
            w.writerow([n, nosaukumi.get(n) or f"Darba devējs (reģ. nr. {n})"])
    print(f"{len(numuri)} darba devēji, nosaukums atrasts {len(nosaukumi)}")


if __name__ == "__main__":
    main()
