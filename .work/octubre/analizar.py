import json, copy, re, hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collections import Counter
import pdfplumber

BASE = Path(__file__).resolve().parent
SOURCE = Path(r'C:\Users\JoseANG3L\Downloads\xavq6Elk - hephys(3).json')
PDF = Path(r'C:\Users\JoseANG3L\Desktop\UV\Semestre 7\Proyecto Integrador\Hephys\Documentos\Reporte de Resultados - Guzman Zavaleta Jose Angel-1.pdf')
TZ = timezone(timedelta(hours=-6))
START = datetime(2026, 10, 1, tzinfo=TZ)
END = datetime(2026, 11, 1, tzinfo=TZ)
def dt(v): return datetime.fromisoformat(v.replace('Z', '+00:00')) if v else None
def local(v): return dt(v).astimezone(TZ).isoformat() if v else None
data = json.loads(SOURCE.read_text(encoding='utf-8'))
actions = sorted(data['actions'], key=lambda a: (a['date'], a['id']))
cards = {c['id']: c for c in data['cards']}
lists = {l['id']: l for l in data['lists']}
labels = {l['id']: l['name'] for l in data['labels']}
created = {a['data']['card']['id']: a['date'] for a in actions if a['type']=='createCard'}
assert len(created) == len(cards) == 44
assert len({a['id'] for a in actions}) == len(actions)
def snapshot(when):
    result = copy.deepcopy(cards)
    for a in reversed(actions):
        if dt(a['date']) < when: break
        cid = a['data'].get('card', {}).get('id')
        if a['type']=='updateCard' and cid in result:
            result[cid].update(a['data'].get('old', {}))
    return {cid:c for cid,c in result.items() if dt(created[cid]) < when}
cutoff = snapshot(END)
baseline = snapshot(START)
done_id = next(l['id'] for l in data['lists'] if l['name']=='Terminados')
project_ids = {cid for cid,c in cards.items() if re.match(r'^\[HEP-\d+\]', c['name'])}
assert len(project_ids)==28
def code(cid): return re.match(r'^\[(HEP-\d+)\]', cards[cid]['name']).group(1)
def listname(cid): return lists[cid]['name']
moves = [a for a in actions if 'listBefore' in a['data'] and 'listAfter' in a['data']]
oct_moves = [a for a in moves if START <= dt(a['date']) < END]
done_moves = [a for a in oct_moves if a['data']['listAfter']['id']==done_id]
assert all(a['data']['card']['id'] in project_ids for a in done_moves)
first_done = {}
for a in done_moves: first_done.setdefault(a['data']['card']['id'], a)
def due_at_action(cid, action):
    state = copy.deepcopy(cards[cid])
    for a in reversed(actions):
        if (a['date'], a['id']) <= (action['date'], action['id']): break
        if a['type']=='updateCard' and a['data'].get('card',{}).get('id')==cid:
            state.update(a['data'].get('old',{}))
    return state.get('due')
rows=[]
for cid in sorted(project_ids, key=lambda k: int(code(k).split('-')[1])):
    c=cutoff[cid]
    name=listname(c['idList'])
    grouping = 'Terminadas' if name=='Terminados' else ('En Proceso' if name in ('En Proceso','En Revisión','Testing') else 'Pendientes')
    first=first_done.get(cid)
    due_done=due_at_action(cid,first) if first else None
    last_move=next((a for a in reversed(moves) if a['data']['card']['id']==cid and dt(a['date']) < END),None)
    entered=(last_move['date'] if last_move else created[cid])
    overdue=bool(c.get('due') and dt(c['due']) < END and name!='Terminados')
    rows.append(dict(id=cid,code=code(cid),name=c['name'],list=name,group=grouping,
        created=local(created[cid]),start=local(c.get('start')),due=local(c.get('due')),
        firstDone=local(first['date']) if first else None,dueAtDone=local(due_done),
        delayDoneDays=(dt(first['date'])-dt(due_done)).total_seconds()/86400 if first and due_done else None,
        entered=local(entered),ageDays=(END-dt(entered)).total_seconds()/86400,
        overdue=overdue,overdueDays=(END-dt(c['due'])).total_seconds()/86400 if overdue else 0,
        newOctober=START<=dt(created[cid])<END,
        labels='; '.join(labels.get(l,l) for l in c.get('idLabels',[])),
        desc=c.get('desc',''),url=c['shortUrl']))
new_rows=[r for r in rows if r['newOctober']]
urgent=[r for r in new_rows if re.search(r'urgenc|urgente|cambio.*requer',r['labels'],re.I)]
summary=dict(sourceSha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),sourceBytes=SOURCE.stat().st_size,
    cards=len(cards),actions=len(actions),lists=len(lists),checklists=len(data['checklists']),
    checkItems=sum(len(c['checkItems']) for c in data['checklists']),
    actionsMin=actions[0]['date'],actionsMax=actions[-1]['date'],
    actionsOctober=sum(START<=dt(a['date'])<END for a in actions),
    actionsAfterOctober=sum(dt(a['date'])>=END for a in actions),
    statuses=dict(Counter(r['list'] for r in rows)),pie=dict(Counter(r['group'] for r in rows)),
    doneUnique=len(first_done),doneMoves=len(done_moves),
    doneOnTime=sum(r['firstDone'] is not None and r['dueAtDone'] is not None and r['delayDoneDays']<=0 for r in rows),
    doneLate=sum(r['firstDone'] is not None and r['dueAtDone'] is not None and r['delayDoneDays']>0 for r in rows),
    doneNoDue=sum(r['firstDone'] is not None and r['dueAtDone'] is None for r in rows),
    newTasks=len(new_rows),newUrgent=len(urgent),baselineTasks=sum(cid in baseline for cid in project_ids),
    newCodes=[r['code'] for r in new_rows],overdueCodes=[r['code'] for r in rows if r['overdue']],
    excluded=len(cards)-len(rows),movesOctober=len(oct_moves),
    wipStrict=sum(r['list'] in ('En Proceso','Testing') for r in rows),
    wipReview=sum(r['list']=='En Revisión' for r in rows))
out=dict(summary=summary,rows=rows,doneMoves=[dict(id=a['id'],cardId=a['data']['card']['id'],code=code(a['data']['card']['id']),date=local(a['date']),before=a['data']['listBefore']['name'],after=a['data']['listAfter']['name']) for a in done_moves],
    raw=data,created=created,sourceName=SOURCE.name)
BASE.mkdir(exist_ok=True,parents=True)
(BASE/'analisis.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
with pdfplumber.open(PDF) as doc:
    (BASE/'referencia.txt').write_text('\n\n'.join(p.extract_text() or '' for p in doc.pages),encoding='utf-8')
    for n in (0,1):
        doc.pages[n].to_image(resolution=90).save(BASE/f'referencia-{n+1}.png')
print(json.dumps(summary,ensure_ascii=False,indent=2))
print('CIERRES',json.dumps([{k:r[k] for k in ('code','firstDone','dueAtDone','delayDoneDays','list')} for r in rows if r['firstDone']],ensure_ascii=False))
print('WIP',json.dumps([{k:r[k] for k in ('code','list','entered','ageDays','due','overdueDays')} for r in rows if r['list'] in ('En Proceso','En Revisión')],ensure_ascii=False))
