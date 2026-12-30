"""Hakee U20 SM-sarjan ottelut Leijonien tulospalvelusta ja kirjoittaa index.html:n."""
import datetime, json, pathlib, subprocess, zoneinfo
SEASON, SUBSERIE = 2027, 3282  # kausi 2026-27, runkosarja
url = ("https://tulospalvelu.leijonat.fi/helpers/getgames?dwl=0&season=%d&subSerieId=%d"
       "&teamid=0&districtid=0&gamedays=-1&dog=&levelid=-1" % (SEASON, SUBSERIE))
levels = json.loads(subprocess.run(["curl", "-fsS", "-m", "30", "-H", "accept: application/json", url],
                                   check=True, capture_output=True).stdout)
now = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Helsinki"))
games = sorted(([g["GameID"], g["GameDateDB"], g["GameTime"][:5], g["HomeTeamAbbrv"], g["AwayTeamAbbrv"], g["RinkName"]]
                for l in levels for g in l["Games"] if g["GameDateDB"] >= now.date().isoformat()),
               key=lambda g: (g[1], g[2], g[3]))
assert games, "ei tulevia otteluita"
data = {"season": SEASON, "fetched": f"{now.day}.{now.month}.{now.year} klo {now:%H.%M}", "games": games}
here = pathlib.Path(__file__).parent
js = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
(here / "index.html").write_text((here / "pohja.html").read_text().replace("/*DATA*/", js))
print(len(games), "ottelua", games[0], games[-1])
