"""Download only approved catalog metadata from the institutional Google Sheet."""
import csv,io,json,os,sys,tempfile,urllib.request,urllib.parse
from build import R,FIELDS,load
sheet=os.environ['GOOGLE_SHEET_ID']
token=os.environ['GOOGLE_ACCESS_TOKEN']
url=f"https://sheets.googleapis.com/v4/spreadsheets/{urllib.parse.quote(sheet,safe='')}/values/{urllib.parse.quote('Trabajos!A:ZZ',safe='')}"
request=urllib.request.Request(url,headers={'Authorization':'Bearer '+token})
with urllib.request.urlopen(request,timeout=45) as response: rows=json.load(response).get('values',[])
if not rows: raise SystemExit('No se encontró la pestaña Trabajos o está vacía.')
headers=[str(x).strip().lower() for x in rows[0]]
required=FIELDS+['publicar','autorizacion']
if not all(x in headers for x in required) or len(set(headers))!=len(headers): raise SystemExit('Revisar encabezados de la plantilla.')
result=[]
for line in rows[1:]:
    row=dict(zip(headers,line))
    if str(row.get('publicar','')).strip().lower()!='sí' or str(row.get('autorizacion','')).strip().lower()!='sí':continue
    result.append({k:str(row.get(k,'')).strip() for k in FIELDS})
target=R/'datos/trabajos.csv'
previous=target.read_bytes()
try:
    with target.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n');w.writeheader();w.writerows(result)
    load()
except Exception:
    target.write_bytes(previous)
    raise
print(f'{len(result)} registros con autorización y publicación aprobadas; revisión manual requerida.')
