import urllib.request
UA={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36","Accept":"*/*"}
urls=[
 "https://live.euronext.com/en/intraday_chart/getChartData/IE00B3XXRP09-XAMS/max",
 "https://live.euronext.com/en/intraday_chart/getChartData/IE00B3XXRP09-XAMS/intraday",
 "https://live.euronext.com/en/ajax/getDetailedQuote/IE00B3XXRP09-XAMS",
 "https://stooq.com/q/d/l/?s=vusa.nl&i=d",
 "https://stooq.com/q/l/?s=vusa.nl&f=sd2t2ohlcv&h&e=csv",
 "https://query2.finance.yahoo.com/v8/finance/chart/VUSA.AS?range=5d&interval=1d",
]
for u in urls:
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20) as r:
            b=r.read(400).decode('utf-8','replace')
            print("OK",r.status,u,"\n   ",b.replace("\n"," | ")[:400])
    except Exception as e:
        print("FAIL",u,e)
