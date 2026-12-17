import json, requests
r = requests.get("https://www.tesourodireto.com.br/o/rentabilidade/investir",
                 headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"}, timeout=20)
d = r.json()
print("TOPO:", {k: (len(v) if isinstance(v, list) else type(v).__name__) for k, v in d.items()})
for k, v in d.items():
    if isinstance(v, list) and v:
        print("\nGRUPO", k, "| campos:", list(v[0].keys()))
        print(json.dumps(v[0], ensure_ascii=False)[:900])
        for t in v:
            print("  -", t.get("treasuryBondName"), "|", t.get("investmentProfitabilityIndexerName"), "|",
                  {kk: t.get(kk) for kk in t if "alue" in kk or "rice" in kk or "Fee" in kk.lower()})
