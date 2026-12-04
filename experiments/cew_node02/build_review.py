"""CEW-NODE-02: narrow, read-only browser inspection of existing graph relations.

Uses a previously reviewed derivative TAV-02S crop; never writes source,
canonical geometry or an engineering approval. Not a generic viewer replacement.
"""
from __future__ import annotations
import base64, hashlib, html, json, re
from pathlib import Path
from PIL import Image
from io import BytesIO

STABLE = {'SG-T02-02': (31,32,6.25), 'SG-T02-01':(32,33,4.95)}
SOURCE_GRAPH_DIGEST = 'sha256:47440f5bba683d166db725e993409b6be50469892e796ebd7d67237bf4a57ef4'


def build(graph:dict, preview:Path)->str:
    if graph.get('schema') != 'CEW_NODE01_DOCUMENTARY_GRAPH_v1' or graph.get('result_digest') != SOURCE_GRAPH_DIGEST:
        raise ValueError('GRAPH_IDENTITY_MISMATCH')
    if graph.get('gates', {}).get('xyz_nodes_qualified') != 0:
        raise ValueError('UNAUTHORIZED_XYZ_PROMOTION')
    if graph.get('authority', {}).get('canonical_geometry_authorized') is not False:
        raise ValueError('UNAUTHORIZED_GEOMETRY_PROMOTION')
    nodes={x['axis_id']:x for x in graph['nodes']}
    for i in [31,32,33]:
        n=nodes[f'TAV-02S:P{i}']
        if n['z_m'] is not None or n['xyz_qualified'] or n['x_m'] is not None or n['y_m'] is not None:
            raise ValueError('NODE_COORDINATE_DRIFT')
    edges={x['edge_id']:x for x in graph['edges']}
    for key,(a,b,metres) in STABLE.items():
        e=edges[key]
        if (e['source_id']!='TAV-02S' or e['from_axis_id']!=f'TAV-02S:P{a}' or
            e['to_axis_id']!=f'TAV-02S:P{b}' or e['documented_interaxis_m']!=metres or
            e['metric_anchor_authorized'] is not False):
            raise ValueError('RELATION_CONTRACT_DRIFT')
    image=Image.open(preview).convert('RGB')
    # Source raster crop of the already reviewed image, not a rescaled metric drawing.
    crop=image.crop((100,460,2132,1004))
    buffer=BytesIO();crop.save(buffer,'PNG',optimize=True)
    encoded=base64.b64encode(buffer.getvalue()).decode('ascii')
    content_sha=hashlib.sha256(preview.read_bytes()).hexdigest()
    model={
      'schema':'CEW_NODE02_READ_ONLY_PILLAR_REVIEW_v1',
      'nodes':[{'id':i,'axis_id':f'TAV-02S:P{i}','level':'ND','x':None,'y':None,'z':None} for i in [31,32,33]],
      'edges':[{'id':key,'from':a,'to':b,'metres':length} for key,(a,b,length) in STABLE.items()],
      'original_source_id':'TAV-02S',
      'preview_derivative_sha256':content_sha,
      'graph_digest':SOURCE_GRAPH_DIGEST,
      'engineering_approval':False,'canonical_geometry_authorized':False,
      'description':'read only visualization of source-bound graph, not metrically registered geometry'
    }
    dataset=json.dumps(model,ensure_ascii=False).replace('<','\\u003c')
    # Anchor points refer to a manually verified derivative preview, NOT source sheet coordinates.
    # The native preview is 2200x2230; crop source x approx 630,1300,1815; y=830.
    template='''<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>CEW — Nodo 32 | Esame documentale</title>
<style>
:root {font-family:system-ui,-apple-system,Segoe UI,sans-serif;color-scheme:light;--navy:#203750;--blue:#1455bd;--muted:#58697c;--pale:#f2f6fa}*{box-sizing:border-box}body{margin:0;background:#e8eef4;color:var(--navy)}main{max-width:1100px;margin:auto;padding:16px}h1{font-size:clamp(1.15rem,3vw,1.8rem);margin:.1em 0}p{line-height:1.55}.eyebrow{font-weight:750;color:#4a627d;letter-spacing:.03em;font-size:.75rem}.status{background:white;border:1px solid #c8d6e5;border-radius:14px;padding:14px;margin:12px 0}.layout{display:grid;grid-template-columns: minmax(0,1.8fr) minmax(245px,1fr);gap:12px}.drawing{position:relative;background:#fff;border:1px solid #c8d6e5;border-radius:12px;overflow:hidden}.drawing img{display:block;width:100%;height:auto}.layer{position:absolute;inset:0;pointer-events:none}.node{position:absolute;top:66%;transform:translate(-50%,-50%);border-radius:50%;border:3px solid #0755b9;background:rgba(255,255,255,.92);color:#082e63;font-size:14px;font-weight:800;min-width:42px;min-height:42px;cursor:pointer;box-shadow:0 2px 6px #0006}.node[aria-pressed=true]{color:white;background:#0755b9;outline:3px solid #ffcc54;outline-offset:2px}.node:focus-visible,button:focus-visible{outline:3px solid #faac00;outline-offset:3px}.n31{left:26.2%}.n32{left:58.7%}.n33{left:84.2%}.panel{background:#fff;border:1px solid #c8d6e5;border-radius:12px;padding:17px}small,.muted{color:var(--muted)}.chip{display:inline-block;background:#eaf1fa;border-radius:20px;padding:5px 10px;margin:3px 4px 3px 0;font-weight:650;font-size:.85rem}.row{display:flex;align-items:center;justify-content:space-between;border-top:1px solid #e1e9f0;padding:12px 0;gap:8px}button.edge{background:#fff;border:1px solid #aebed0;padding:8px;border-radius:9px;color:#164d92;cursor:pointer;text-align:left}button.edge:hover{background:#e8f4ff}.edge.active{background:#dceeff;border:2px solid #1761c5;font-weight:bold}.warning{font-size:.87rem;background:#fff5e3;border-left:4px solid #a36a00;padding:10px;margin:10px 0}.notice{font-size:.88rem;color:#425870}.pill{padding:3px 8px;border-radius:12px;background:#d9e8fc}.footer{font-size:.75rem;color:#516779;overflow-wrap:anywhere;margin-top:12px}.rel-line{stroke:#d0780b;stroke-width:6;stroke-linecap:round;opacity:.85}.rel-line.off{opacity:.08}.rel-caption{font-weight:700;font-size:17px;fill:#704700;stroke:#fff;stroke-width:4;paint-order:stroke}
@media(max-width:700px){.layout{grid-template-columns:1fr}main{padding:10px}.node{min-width:35px;min-height:35px;top:66%}.panel{padding:12px}}
</style></head>
<body><main><div class="eyebrow">CEW · DIMOSTRATORE FUNZIONANTE · SOLA LETTURA</div><h1>TAV-02S — Esame del pilastro 32</h1><p class="muted">Seleziona un pilastro sul disegno o una relazione nel pannello. Sono evidenziate soltanto le quote già documentate.</p>
<div class="status"><strong>Stato: grafo documentale acquisito · modello 3D metrico non qualificato</strong><div class="notice">Originale conservato separatamente. La foto qui mostrata è una <b>anteprima derivata</b> già verificata. Le posizioni degli indicatori servono alla navigazione, non alla misurazione.</div></div>
<div class="layout"><div class="drawing" aria-label="Estratto grafico della carpenteria TAV-02S, pilastri 31, 32 e 33"><img alt="Carpenteria originale scansita: pilastri 31, 32 e 33 e quote manoscritte" src="data:image/png;base64,IMAGE_BYTES"/>
<svg class="layer" viewBox="0 0 2032 544" preserveAspectRatio="none" aria-hidden="true"><line data-rel="SG-T02-02" class="rel-line" x1="530" y1="370" x2="1200" y2="370"/><line data-rel="SG-T02-01" class="rel-line" x1="1200" y1="370" x2="1715" y2="370"/></svg>
<button class="node n31" data-node="31" aria-pressed="false" aria-label="Seleziona pilastro 31">31</button><button class="node n32" data-node="32" aria-pressed="true" aria-label="Seleziona pilastro 32">32</button><button class="node n33" data-node="33" aria-pressed="false" aria-label="Seleziona pilastro 33">33</button>
</div><section class="panel"><div class="eyebrow">ELEMENTO SELEZIONATO</div><h2 id="selection">Pilastro 32</h2><span class="chip">TAV-02S</span><span class="chip">Coordinate X/Y/Z: ND</span><p class="notice">L'identità è attestata nella sola tavola. Non è stato stabilito il collegamento ai livelli né ad altri elaborati.</p><div id="relations" aria-live="polite"></div><div class="warning">La conferma della corretta lettura delle quote non autorizza la calibrazione metrica, il modello strutturale o le verifiche di sicurezza.</div><button id="reset" class="edge">Torna al pilastro 32</button></section></div>
<div class="footer">Grafo: GRAPH_DIGEST · Anteprima derivata SHA-256: PREVIEW_SHA · Nessuna modifica alle sorgenti o ai dati canonici.</div></main>
<script type="application/json" id="cew-evidence">EVIDENCE_JSON</script>
<script>
'use strict';
const data=JSON.parse(document.getElementById('cew-evidence').textContent);
const relations=document.getElementById('relations');
let chosen=32;
const label=e=>`${e.from} ↔ ${e.to}: ${e.metres.toFixed(2).replace('.',',')} m`;
function display(p){
  chosen=p;document.getElementById('selection').textContent=`Pilastro ${p}`;
  document.querySelectorAll('[data-node]').forEach(x=>x.setAttribute('aria-pressed',String(Number(x.dataset.node)===p)));
  relations.replaceChildren();
  const connected=data.edges.filter(e=>e.from===p||e.to===p);
  for(const e of connected){
    const div=document.createElement('div');div.className='row';
    const button=document.createElement('button');button.className='edge active';button.textContent=label(e);button.setAttribute('data-edge',e.id);button.addEventListener('click',()=>highlight(e.id));
    const ref=document.createElement('small');ref.textContent=e.id;
    div.append(button,ref);relations.append(div);
  }
  document.querySelectorAll('.rel-line').forEach(x=>x.classList.toggle('off',!connected.some(e=>e.id===x.dataset.rel)));
  if(!connected.length){const p=document.createElement('p');p.textContent='Nessuna relazione documentale disponibile';relations.append(p);}
}
function highlight(id){document.querySelectorAll('.rel-line').forEach(x=>x.classList.toggle('off',x.dataset.rel!==id));document.querySelectorAll('.edge[data-edge]').forEach(x=>x.classList.toggle('active',x.dataset.edge===id));}
document.querySelectorAll('[data-node]').forEach(x=>x.addEventListener('click',()=>display(Number(x.dataset.node))));
document.getElementById('reset').addEventListener('click',()=>display(32));
display(32);
</script></body></html>'''
    return template.replace('IMAGE_BYTES',encoded).replace('EVIDENCE_JSON',dataset).replace('GRAPH_DIGEST',html.escape(SOURCE_GRAPH_DIGEST)).replace('PREVIEW_SHA',content_sha)


def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--graph',required=True);p.add_argument('--preview',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();document=build(json.loads(Path(a.graph).read_text()),Path(a.preview));Path(a.out).write_text(document,encoding='utf-8')
if __name__=='__main__':main()