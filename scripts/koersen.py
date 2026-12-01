"""Haalt koersen van VUSA en VWRL (Euronext Amsterdam) op en schrijft koersen.json.

Bron: EODHD (gratis plan: 20 calls per dag, koersen 15 min vertraagd, 1 jaar slotkoersen).
De API-sleutel staat als GitHub-secret EODHD_API_KEY en komt nooit in de repository.
Per run: 2 calls voor de actuele koers; 1x per dag 2 calls voor de slotkoersen van het afgelopen jaar.
"""
import json, os, sys, urllib.request, urllib.parse, datetime

FONDSEN = [
    {"ticker": "VUSA", "code": "VUSA.AS", "naam": "Vanguard S&P 500"},
    {"ticker": "VWRL", "code": "VWRL.AS", "naam": "Vanguard FTSE All-World"},
]
KEY = os.environ.get("EODHD_API_KEY", "").strip()
UA = {"User-Agent": "ochtendbericht-koersen/1.0"}


def get(path, **params):
    params.update(api_token=KEY, fmt="json")
    url = f"https://eodhd.com/api/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def num(x):
    try:
        return round(float(x), 2)
    except (TypeError, ValueError):
        return None


def main():
    if not KEY:
        print("Geen EODHD_API_KEY ingesteld; koersen worden niet bijgewerkt.")
        return
    try:
        oud = json.load(open("koersen.json"))
    except Exception:
        oud = {}
    oud_per = {f["ticker"]: f for f in oud.get("fondsen", [])}
    vandaag = datetime.date.today().isoformat()
    eod_nodig = oud.get("eod_datum") != vandaag
    uit = []
    for f in FONDSEN:
        o = oud_per.get(f["ticker"], {})
        rec = {"ticker": f["ticker"], "naam": f["naam"], "munt": "EUR",
               "koers": o.get("koers"), "vorige_slot": o.get("vorige_slot"), "tijd": o.get("tijd"),
               "reeks": o.get("reeks", [])}
        try:
            rt = get(f"real-time/{f['code']}")
            k, v = num(rt.get("close")), num(rt.get("previousClose"))
            if k is not None:
                rec["koers"], rec["vorige_slot"] = k, v
                ts = rt.get("timestamp")
                if isinstance(ts, (int, float)):
                    rec["tijd"] = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).isoformat()
        except Exception as e:
            print("Actuele koers", f["code"], "mislukt:", e)
        if eod_nodig or not rec["reeks"]:
            try:
                van = (datetime.date.today() - datetime.timedelta(days=370)).isoformat()
                rows = get(f"eod/{f['code']}", **{"from": van, "period": "d"})
                reeks = [[r["date"], num(r.get("close"))] for r in rows if num(r.get("close")) is not None]
                if reeks:
                    rec["reeks"] = reeks
            except Exception as e:
                print("Slotkoersen", f["code"], "mislukt:", e)
        # laatste punt van de lijn gelijk aan de actuele koers
        if rec["koers"] is not None and rec["tijd"]:
            dag = rec["tijd"][:10]
            r = [x for x in rec["reeks"] if x[0] < dag]
            rec["reeks"] = r + [[dag, rec["koers"]]]
        uit.append(rec)
    nieuw = {"bijgewerkt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
             "eod_datum": vandaag if eod_nodig else oud.get("eod_datum"), "fondsen": uit}
    json.dump(nieuw, open("koersen.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(json.dumps([{k: v for k, v in f.items() if k != "reeks"} for f in uit], ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
