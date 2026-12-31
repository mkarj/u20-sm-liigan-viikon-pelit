"""Hakee sarjojen ottelut Leijonien tulospalvelusta ja kirjoittaa kunkin sarjan index.html:n."""
import datetime, html, json, pathlib, subprocess, time, zoneinfo

SEASON = 2027  # kausi 2026-27
SARJAT = [  # kansio, subSerieId, otsikko, alaviitteen alku
    (".", 3282, "U20 SM-liigan pelit", "U20 SM-liigan nykyinen nimi on U20 SM-sarja."),
    ("2-divisioona-lohko-1", 202, "II-divisioonan pelit, lohko 1", "Miesten II-divisioona, lohko 1."),
]
here = pathlib.Path(__file__).parent


def hae(subserie):
    url = ("https://tulospalvelu.leijonat.fi/helpers/getgames?dwl=0&season=%d&subSerieId=%d"
           "&teamid=0&districtid=0&gamedays=-1&dog=&levelid=-1" % (SEASON, subserie))
    for yritys in range(2):
        if yritys:
            time.sleep(20)
        haku = subprocess.run(["curl", "--fail-with-body", "-sS", "-m", "30", "-H", "accept: application/json", url],
                              stdout=subprocess.PIPE, text=True)  # curlin virhe näkyy lokissa
        if haku.returncode == 0:
            games = [g for level in json.loads(haku.stdout) for g in level["Games"]]
            if games:
                return games
        print("Haku epäonnistui. Palvelimen vastaus:", haku.stdout[:800])
    return None


onnistui = 0
for kansio, subserie, otsikko, alku in SARJAT:
    kaikki = hae(subserie)
    if not kaikki:
        print(f"::warning::{otsikko}: haku epäonnistui, sivulle jäävät edelliset ottelut")
        continue
    now = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Helsinki"))
    games = sorted(([g["GameID"], g["GameDateDB"], g["GameTime"][:5], g["HomeTeamAbbrv"], g["AwayTeamAbbrv"], g["RinkName"]]
                    for g in kaikki if g["GameDateDB"] >= now.date().isoformat()),
                   key=lambda g: (g[1], g[2], g[3]))
    data = {"season": SEASON, "fetched": f"{now.day}.{now.month}.{now.year} klo {now:%H.%M}", "games": games}
    sivu = (here / "pohja.html").read_text()
    sivu = sivu.replace("{{OTSIKKO}}", html.escape(otsikko)).replace("{{ALKU}}", html.escape(alku))
    sivu = sivu.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))
    (here / kansio).mkdir(exist_ok=True)
    (here / kansio / "index.html").write_text(sivu)
    onnistui += 1
    print(otsikko, len(games), "ottelua", games[:1], games[-1:])
if not onnistui:
    raise SystemExit("Yhdenkään sarjan haku ei onnistunut.")
