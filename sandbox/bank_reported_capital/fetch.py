# level: L0_SPECULATIVE (sandbox). Fetch FDIC failures 2008-2025 and their quarterly reports. 1984-1994 is NOT fetched (kept unseen).
import json, urllib.request, urllib.parse, time, os, sys
B = "https://api.fdic.gov/banks/"
def get(ep, **q):
    u = B + ep + "?" + urllib.parse.urlencode(q)
    for k in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script"}), timeout=90))
        except Exception as e: print("retry", e, file=sys.stderr); time.sleep(3 * (k + 1))
    raise SystemExit(u)
os.makedirs("fdic", exist_ok=True)
f = get("failures", filters='FAILYR:["2008" TO "2025"]', limit=1000, sort_by="FAILDATE", sort_order="ASC")
F = [r["data"] for r in f["data"]]; json.dump(F, open("fdic/failures.json", "w")); print("failures", f["meta"]["total"], len(F), sorted(F[0]))
cert = sorted({int(r["CERT"]) for r in F if r.get("CERT") and r.get("RESTYPE") == "FAILURE"}); print("certs", len(cert))
flds = "CERT,REPDTE,ASSET,EQ,NETINC,NETINCQ,NTLNLS,ELNATR,LNATRES,NCLNLS,P3ASSET,NAASSET,ORE,EQCDIV,EQCDIVQ,DEP,LNLSGR"
out = []
for i in range(0, len(cert), 20):
    c = ' OR '.join(f'CERT:{x}' for x in cert[i:i + 20]); off = 0
    while True:
        d = get("financials", filters=f'({c}) AND REPDTE:[20030101 TO 20251231]', fields=flds, limit=10000, offset=off, sort_by="REPDTE")
        out += [r["data"] for r in d["data"]]; off += len(d["data"])
        if off >= d["meta"]["total"] or not d["data"]: break
    time.sleep(.3)
json.dump(out, open("fdic/fin.json", "w")); print("rows", len(out), out[0])
