import requests
from src.fontes.tesouro import URL, HEADERS_TD
for u,h in [(URL,HEADERS_TD),(URL,{"User-Agent":"Mozilla/5.0"}),
            ("https://www.tesourodireto.com.br/o/rentabilidade/investir",{"User-Agent":"Mozilla/5.0","Accept":"application/json"}),
            ("https://www.tesourodireto.com.br/titulos/precos-e-taxas.htm",{"User-Agent":"Mozilla/5.0"})]:
    try:
        r=requests.get(u,headers=h,timeout=20)
        print(r.status_code, r.headers.get("content-type"), u[:90], r.text[:200].replace("\n"," "))
    except Exception as e:
        print("erro",u[:90],e)
import io,csv
u="https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/resource/796d2059-14e9-44e3-80c9-2d9e30b405c1/download/PrecoTaxaTesouroDireto.csv"
try:
    r=requests.get(u,timeout=60); print("transparente",r.status_code,len(r.content)); 
    linhas=r.content.decode("latin-1").splitlines(); print(linhas[0]); print(linhas[-1]); print(linhas[1])
except Exception as e: print("erro transparente",e)
