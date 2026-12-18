import csv,json,html,re,shutil,pathlib,sys
from urllib.parse import urlparse
R=pathlib.Path(__file__).resolve().parents[1]; D=R/'dist'; cfg=json.loads((R/'datos/config.json').read_text()); E=lambda x:html.escape(str(x),quote=True)
FIELDS='id titulo autores licenciatura modalidad anio asesor resumen palabras_clave pdf_url licencia'.split()
def load():
    with (R/'datos/trabajos.csv').open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=FIELDS: raise ValueError('Encabezados incompatibles')
        data=list(reader)
    seen=set()
    for i,r in enumerate(data,2):
        if None in r or any(v is None for v in r.values()):raise ValueError(f'Fila {i}: número de celdas incorrecto')
        for k in ['id','titulo','autores','licenciatura','modalidad','anio']:
            if not r[k].strip(): raise ValueError(f'Fila {i}: falta {k}')
        if not re.fullmatch(r't[0-9]{4,}',r['id']) or r['id'] in seen: raise ValueError(f'Fila {i}: ID inválido o duplicado')
        seen.add(r['id'])
        if r['licenciatura'] not in cfg['licenciaturas'] or r['modalidad'] not in cfg['modalidades']:raise ValueError(f'Fila {i}: opción no reconocida')
        if not re.fullmatch(r'20[0-9]{2}|19[0-9]{2}',r['anio']):raise ValueError(f'Fila {i}: año inválido')
        if r['pdf_url']:
            u=urlparse(r['pdf_url'])
            if u.scheme!='https' or not u.hostname or u.username or u.password:raise ValueError(f'Fila {i}: enlace PDF inválido')
    return data
def layout(title,content,base='',script=''):
    robots='index,follow' if cfg['indexar'] else 'noindex,nofollow'
    email=f'<a href="mailto:{E(cfg["correo"])}">Contacto institucional</a>' if cfg['correo'] else ''
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="{robots}"><title>{E(title)} | ENFT</title><link rel="stylesheet" href="{base}style.css"></head><body><header class="site-top"><div class="wrap top-inner"><a class="brand" href="{base}index.html"><span class="mark">ENFT</span><span><strong>Escuela Normal Fronteriza Tijuana</strong><small>Repositorio institucional</small></span></a><nav class="nav" aria-label="Menú principal"><a href="{base}index.html">Catálogo</a><a href="{base}acerca.html">Acerca del repositorio</a></nav></div></header>{content}<footer class="foot"><div class="wrap foot-inner"><span>Escuela Normal Fronteriza Tijuana · Tijuana, Baja California</span><span>{email}</span></div></footer>{script}</body></html>'''
def opts(items):
    return ''.join(f'<option value="{E(x)}">{E(x)}</option>' for x in items)
def build():
    data=load()
    if D.exists():shutil.rmtree(D)
    D.mkdir();shutil.copy(R/'src/style.css',D);shutil.copy(R/'src/catalog.js',D)
    years=sorted({r['anio'] for r in data},reverse=True)
    programs=''.join(f'<button type="button" class="program" data-program="{E(p)}">{E(p)} <small>{sum(r["licenciatura"]==p for r in data)}</small></button>' for p in cfg['licenciaturas'])
    js=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
    icon='<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M10 5h20l8 8v30H10zM29 5v10h9M17 24h14M17 31h14"/></svg>'
    content=f'''<section class="hero"><div class="wrap hero-inner"><div><p class="eyebrow">Formación docente · Licenciaturas</p><h1>Repositorio institucional de trabajos de titulación</h1><p>Consulta la producción académica de las y los egresados de la Escuela Normal Fronteriza Tijuana.</p></div><div class="hero-stat"><strong>{len(data)}</strong><span>trabajos disponibles en el catálogo</span></div></div></section><main class="wrap content"><div class="catalog-layout"><aside class="side"><h2>Licenciaturas</h2><p>Explora los trabajos por programa educativo.</p><div class="programs"><button type="button" class="program active" data-program="">Todas las licenciaturas <small>{len(data)}</small></button>{programs}</div></aside><section class="results" aria-label="Catálogo de trabajos"><h2>Explorar el catálogo</h2><div class="searchbox"><input id="search" type="search" aria-label="Buscar trabajos" placeholder="Buscar por título, autor o palabra clave"></div><div class="filters"><label>Licenciatura<select id="program"><option value="">Todas</option>{opts(cfg['licenciaturas'])}</select></label><label>Año<select id="year"><option value="">Todos</option>{opts(years)}</select></label><label>Modalidad<select id="mode"><option value="">Todas</option>{opts(cfg['modalidades'])}</select></label><label>Ordenar<select id="sort"><option value="">Más recientes</option><option value="old">Más antiguos</option><option value="title">Título A–Z</option></select></label></div><div class="toolbar"><span id="count" aria-live="polite">{len(data)} trabajos</span><div><button class="btn secondary small" id="clear">Limpiar filtros</button> <button class="btn secondary small" id="export">Descargar CSV</button></div></div><div id="list"></div><div class="empty" id="empty">{icon}<h3 id="empty-title">El catálogo está en preparación</h3><p id="empty-text">Los trabajos aprobados aparecerán aquí.</p><button class="btn secondary small" id="clear-empty" hidden>Quitar filtros</button></div></section></div></main>'''
    (D/'index.html').write_text(layout(cfg['titulo'],content,script=f'<script id="records" type="application/json">{js}</script><script src="catalog.js"></script>'),encoding='utf-8')
    about='''<main class="wrap detail"><h1>Acerca del repositorio</h1><p>Este catálogo institucional está destinado a organizar y dar acceso a trabajos de titulación de los programas de licenciatura de la Escuela Normal Fronteriza Tijuana.</p><h2>Consulta y citación</h2><p>Cada registro reúne los datos bibliográficos del trabajo y, cuando se autoriza, un enlace al texto completo. La ficha incluye una cita de referencia.</p><h2>Incorporación de trabajos</h2><p>La incorporación de documentos se realiza mediante el proceso de revisión y autorización que establezca la institución. Los trabajos que no cuenten con autorización de difusión no deben publicarse.</p><h2>Derechos y privacidad</h2><p>La presencia de un trabajo en el catálogo no implica autorización para reproducirlo o modificarlo. Consulta las condiciones de uso de cada registro.</p></main>'''
    (D/'acerca.html').write_text(layout('Acerca del repositorio',about),encoding='utf-8')
    for r in data:
        target=D/'trabajos'/r['id'];target.mkdir(parents=True)
        details=''.join(f'<dt>{label}</dt><dd>{E(r[k])}</dd>' for k,label in [('autores','Autoría'),('licenciatura','Licenciatura'),('modalidad','Modalidad'),('anio','Año'),('asesor','Asesoría'),('palabras_clave','Palabras clave'),('licencia','Condiciones de uso')] if r[k])
        citation=f"{r['autores'].replace(';','; ')} ({r['anio']}). {r['titulo']} [{r['modalidad']}, Escuela Normal Fronteriza Tijuana]."
        if cfg['url']: citation+=' '+cfg['url'].rstrip('/')+'/trabajos/'+r['id']+'/'
        pdf=f'<a class="btn" href="{E(r["pdf_url"])}" target="_blank" rel="noopener noreferrer">Consultar texto completo (PDF)</a>' if r['pdf_url'] else '<p class="notice">Texto completo no disponible en acceso público.</p>'
        body=f'<main class="wrap detail"><a href="../../index.html">Volver al catálogo</a><p class="meta">{E(r["modalidad"])} · {E(r["anio"])}</p><h1>{E(r["titulo"])}</h1><dl class="details">{details}</dl>'+ (f'<h2>Resumen</h2><p>{E(r["resumen"])}</p>' if r['resumen'] else '')+f'<h2>Documento</h2>{pdf}<h2>Referencia bibliográfica sugerida</h2><div class="citation"><p id="citation">{E(citation)}</p><button class="btn secondary" id="copy">Copiar referencia</button><span id="feedback" role="status"></span></div></main>'
        script='<script>document.getElementById("copy").onclick=async()=>{try{await navigator.clipboard.writeText(document.getElementById("citation").textContent);document.getElementById("feedback").textContent=" Referencia copiada."}catch{document.getElementById("feedback").textContent=" Selecciona el texto para copiarlo."}};</script>'
        (target/'index.html').write_text(layout(r['titulo'],body,'../../',script),encoding='utf-8')
    (D/'robots.txt').write_text('User-agent: *\nDisallow: /\n' if not cfg['indexar'] else 'User-agent: *\nAllow: /\n')
    (D/'.nojekyll').touch()
    print(f'Construido: {len(data)} registros.')
if __name__=='__main__':build()
