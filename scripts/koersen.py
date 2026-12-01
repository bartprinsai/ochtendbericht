"""Haalt koersen van VUSA en VWRL (Euronext Amsterdam) op en schrijft koersen.json."""
import json, time, urllib.request, datetime

FONDSEN = [
    {"ticker": "VUSA", "symbol": "VUSA.AS", "naam": "Vanguard S&P 500"},
    {"ticker": "VWRL", "symbol": "VWRL.AS", "naam": "Vanguard FTSE All-World"},
]
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}


def haal(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=1y&interval=1d&includePrePost=false"
    for poging in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                return json.load(r)["chart"]["result"][0]
        except Exception as e:  # netwerk of tijdelijke blokkade
            fout = e
            time.sleep(5 * (poging + 1))
    raise fout


def main():
    try:
        oud = json.load(open("koersen.json"))
    except Exception:
        oud = {"fondsen": []}
    oud_per = {f["ticker"]: f for f in oud.get("fondsen", [])}
    uit = []
    for f in FONDSEN:
        try:
            res = haal(f["symbol"])
            meta = res["meta"]
            ts = res.get("timestamp") or []
            closes = (res.get("indicators", {}).get("quote") or [{}])[0].get("close") or []
            reeks = [
                [datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date().isoformat(), round(c, 2)]
                for t, c in zip(ts, closes) if c is not None
            ]
            prijs = meta.get("regularMarketPrice")
            vorig = None
            # vorige slotkoers = laatste slot vóór de dag van de huidige koers
            dag = datetime.datetime.fromtimestamp(meta.get("regularMarketTime", 0), datetime.timezone.utc).date().isoformat()
            eerder = [c for d, c in reeks if d < dag]
            if eerder:
                vorig = eerder[-1]
            if vorig is None:
                vorig = meta.get("chartPreviousClose")
            uit.append({
                "ticker": f["ticker"], "naam": f["naam"], "munt": meta.get("currency", "EUR"),
                "koers": round(prijs, 2) if prijs is not None else None,
                "vorige_slot": round(vorig, 2) if vorig is not None else None,
                "tijd": datetime.datetime.fromtimestamp(meta.get("regularMarketTime", 0), datetime.timezone.utc).isoformat(),
                "jaar_hoog": round(meta.get("fiftyTwoWeekHigh"), 2) if meta.get("fiftyTwoWeekHigh") else None,
                "jaar_laag": round(meta.get("fiftyTwoWeekLow"), 2) if meta.get("fiftyTwoWeekLow") else None,
                "reeks": reeks,
            })
        except Exception as e:
            print("Kon", f["symbol"], "niet ophalen:", e)
            if f["ticker"] in oud_per:
                uit.append(oud_per[f["ticker"]])
    json.dump({"bijgewerkt": datetime.datetime.now(datetime.timezone.utc).isoformat(), "fondsen": uit},
              open("koersen.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print(json.dumps([{k: v for k, v in f.items() if k != "reeks"} for f in uit], ensure_ascii=False))


if __name__ == "__main__":
    main()
