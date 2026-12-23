"""Static check of the Desktop-saved PBIP; no DAX engine or rendering is simulated."""
from pathlib import Path
import json, base64, zlib, re, hashlib
ROOT=Path(__file__).resolve().parents[1]
BI=ROOT/'dashboards/PowerBI'
def read(path): return json.loads(path.read_text(encoding='utf-8-sig'))
project=read(BI/'RideSharing.pbip')
report=BI/project['artifacts'][0]['report']['path']
model_dir=(report/read(report/'definition.pbir')['datasetReference']['byPath']['path']).resolve()
assert model_dir.is_dir()
model=read(model_dir/'model.bim')['model']
tables={t['name']:t for t in model['tables']}
assert set(tables)=={'Rides','Drivers','Users','Payments','SupportTickets','UserKeys','Calendar'}
columns={name:{c['name'] for c in t['columns']} for name,t in tables.items()}
measures={name:{m['name'] for m in t.get('measures',[])} for name,t in tables.items()}
rels=model['relationships']
expected={('Rides','DriverID','Drivers','DriverID'),('Rides','UserID','UserKeys','UserID'),('Users','UserID','UserKeys','UserID'),('Payments','RideID','Rides','RideID'),('SupportTickets','RideID','Rides','RideID'),('Rides','RideDate','Calendar','Date')}
assert {(r['fromTable'],r['fromColumn'],r['toTable'],r['toColumn']) for r in rels}==expected
for r in rels:
    assert r.get('fromCardinality','many')=='many' and r.get('toCardinality','one')=='one' and r.get('crossFilteringBehavior','oneDirection')=='oneDirection' and r.get('isActive',True)
    assert r['fromColumn'] in columns[r['fromTable']] and r['toColumn'] in columns[r['toTable']]
snapshot_hashes={}
for t in ['Rides','Drivers','Users','Payments','SupportTickets']:
    expr=tables[t]['partitions'][0]['source']['expression']
    if isinstance(expr,list): expr='\n'.join(expr)
    b64=re.search(r'Binary\.FromText\("([^"]+)"\s*,\s*BinaryEncoding\.Base64\)',expr).group(1)
    raw=zlib.decompress(base64.b64decode(b64),wbits=-15)
    assert raw==(ROOT/'data/processed'/f'{t}.csv').read_bytes(),t
    snapshot_hashes[t]=hashlib.sha256(raw).hexdigest()
# Native Desktop normalized query metadata. Check model references, not rendered results.
def inspect(node):
    n=0
    if isinstance(node,dict):
        for kind in ('Column','Measure'):
            field=node.get(kind)
            if isinstance(field,dict) and 'Property' in field:
                ref=field.get('Expression',{}).get('SourceRef',{}).get('Entity')
                if ref:
                    assert field['Property'] in (columns if kind=='Column' else measures)[ref],(kind,ref,field['Property'])
                    n+=1
        for value in node.values(): n+=inspect(value)
    elif isinstance(node,list):
        for value in node: n+=inspect(value)
    return n
rd=report/'definition'; pages=read(rd/'pages/pages.json')['pageOrder']; page_summary=[]; seen=0; refs=0
for id in pages:
    folder=rd/'pages'/id; page=read(folder/'page.json'); rects=[]
    for f in sorted(folder.glob('visuals/*/visual.json')):
        v=read(f); pos=v['position']
        x,y,w,h=(pos[k] for k in ('x','y','width','height'))
        assert x>=-0.01 and y>=-0.01 and x+w<=page['width']+.01 and y+h<=page['height']+.01 and w>0 and h>0,(page['displayName'],f)
        for ox,oy,ow,oh,other in rects:
            assert not (min(x+w,ox+ow)-max(x,ox)>.01 and min(y+h,oy+oh)-max(y,oy)>.01),(page['displayName'],v['name'],other)
        rects.append((x,y,w,h,v['name']))
        refs+=inspect(v.get('visual',{}).get('query',{}))
        seen+=1
    page_summary.append({'page':page['displayName'],'visuals':len(rects)})
assert len(pages)==8 and seen==62
assert sum(map(len,measures.values()))==36
calc=sum(sum(c.get('type')=='calculated' for c in t['columns']) for t in tables.values())
assert calc==12
for f in BI.rglob('*.json'): read(f)
summary={'check':'PASS — static Desktop-saved PBIP source audit','tables':len(tables),'relationships':len(rels),'measures':sum(map(len,measures.values())),'calculated_columns':calc,'pages':page_summary,'visuals':seen,'field_references_checked':refs,'all_visuals_within_canvas':True,'no_visual_overlaps':True,'embedded_csv_sha256':snapshot_hashes,'model_sha256':hashlib.sha256((model_dir/'model.bim').read_bytes()).hexdigest(),'limitations':'No independent Power BI Desktop rendering or DAX execution in this environment. Compare live values with powerbi_validation_targets.csv.'}
(ROOT/'reports/powerbi_structure_validation.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
