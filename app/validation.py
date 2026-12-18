"""Servera puses datu pārbaude. Atgriež (tīrie dati, kļūdu saraksts) ar saprotamiem paziņojumiem."""
from datetime import date


def _skaitlis(s):
    s = (s or "").strip().replace(",", ".")
    if s == "":
        return None, None
    try:
        return float(s), None
    except ValueError:
        return None, "nav skaitlis"


def parbaudit_vakanci(forma: dict, kategoriju_ids: set[int], deveju_nr: set[str]):
    kl = []
    nos = (forma.get("nosaukums") or "").strip()
    if len(nos) < 3:
        kl.append("Nosaukumam jābūt vismaz 3 rakstzīmēm garam.")
    elif len(nos) > 200:
        kl.append("Nosaukums nedrīkst būt garāks par 200 rakstzīmēm.")

    try:
        kat = int(forma.get("kategorija_id") or 0)
    except ValueError:
        kat = 0
    if kat not in kategoriju_ids:
        kl.append("Izvēlies kategoriju no saraksta.")

    alga_no, e1 = _skaitlis(forma.get("alga_no"))
    alga_lidz, e2 = _skaitlis(forma.get("alga_lidz"))
    if e1:
        kl.append("Alga no: ievadi skaitli, piemēram, 1200.")
    if e2:
        kl.append("Alga līdz: ievadi skaitli, piemēram, 1800.")
    for v, nm in ((alga_no, "Alga no"), (alga_lidz, "Alga līdz")):
        if v is not None and v < 0:
            kl.append(f"{nm} nedrīkst būt negatīva.")
    if alga_no is not None and alga_lidz is not None and alga_lidz < alga_no:
        kl.append("Alga līdz nedrīkst būt mazāka par algu no.")

    termins = None
    t = (forma.get("pieteiksanas_termins") or "").strip()
    if t:
        try:
            termins = date.fromisoformat(t)
        except ValueError:
            kl.append("Pieteikšanās termiņam jābūt datumam formātā GGGG-MM-DD.")

    vieta = (forma.get("vieta") or "").strip()
    if not vieta:
        kl.append("Norādi darba vietu (adresi vai pilsētu).")

    devejs = (forma.get("darba_devejs_reg_nr") or "").strip()
    if devejs and devejs not in deveju_nr:
        kl.append("Izvēlies darba devēju no saraksta vai atstāj lauku tukšu.")

    dati = dict(nosaukums=nos, kategorija_id=kat, alga_no=alga_no, alga_lidz=alga_lidz,
                pieteiksanas_termins=termins, vieta=vieta[:200],
                slodze=(forma.get("slodze") or "").strip()[:60],
                darba_devejs_reg_nr=devejs or None)
    return dati, kl
