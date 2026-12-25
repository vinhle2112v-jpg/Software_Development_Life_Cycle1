"""SDLC 4.0.0. Local registry, impact analysis, design review and snapshots."""
import argparse
from collections import defaultdict, deque
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CATALOG = json.loads((HERE / 'catalog.json').read_text(encoding="utf-8"))
POLICY = json.loads((HERE.parent / 'authority.json').read_text(encoding="utf-8"))
STATES = ['CURRENT', 'CHECK_IMPACT', 'REVIEW_REQUIRED', 'STALE']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(row, names):
    for name in names.split():
        require(isinstance(row.get(name), str) and row[name].strip(), f"Thiếu {name} tại {row.get('id','hồ sơ')}")


def time_of(value):
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    require(stamp.tzinfo, 'Cần múi giờ')
    return stamp


def unique(rows):
    by_id = {}
    for row in rows:
        fields(row, 'id')
        require(row['id'] not in by_id, 'Trùng ID '+row['id'])
        by_id[row['id']] = row
    return by_id


def authority(tags):
    require(isinstance(tags,list) and tags, 'Thiếu loại quyết định')
    classes = {tag: level for level in POLICY['precedence'] for tag in POLICY[level]}
    required = {classes.get(tag, POLICY['unknown']) for tag in tags}
    return next(level for level in POLICY['precedence'] if level in required)


def ids(row, name):
    values = row.get(name, [])
    require(isinstance(values,list) and all(isinstance(v,str) and v for v in values), 'Sai danh sách '+name)
    return values


def graph(reg):
    require(reg['contract_version']=='1.1', 'Sai phiên bản registry')
    nodes = unique(reg['artifacts'])
    unique(reg['history'])
    hard, soft = defaultdict(list), defaultdict(list)
    paths = set()
    for key, row in nodes.items():
        fields(row,'type owner_skill version path status freshness')
        owner = CATALOG[row['owner_skill']]
        require(row['type'] in owner['outputs'], 'Sai chủ sở hữu '+key)
        require(row['freshness'] in STATES, 'Sai freshness '+key)
        path = Path(row['path'])
        require(len(path.parts)>1 and path.as_posix()==row['path'] and path.parts[0]=='artifacts' and '..' not in path.parts and path not in paths, 'Sai hoặc trùng path '+key)
        paths.add(path)
        for name, edges in [('depends_on',hard), ('checks',soft)]:
            for parent in ids(row,name):
                require(parent in nodes and parent!=key, 'Phụ thuộc sai '+parent)
                edges[parent].append(key)
        ids(row,'refs')
        ids(row,'decision_ids')
    incoming = {key:len(ids(row,'depends_on')) for key,row in nodes.items()}
    queue = deque(key for key in nodes if not incoming[key])
    while queue:
        for child in hard[queue.popleft()]:
            incoming[child] -= 1
            if not incoming[child]:
                queue.append(child)
    require(not any(incoming.values()), 'Vòng phụ thuộc cứng')
    return nodes, hard, soft


def impact(reg, changed):
    nodes, hard, soft = graph(reg)
    affected = {}
    queue = deque()
    for source in changed:
        found = False
        for key,row in nodes.items():
            if source in [key]+ids(row,'refs')+ids(row,'decision_ids'):
                found = True
                affected[key] = 'STALE'
                queue.append(key)
        require(found,'Chưa ánh xạ ID '+source)
    while queue:
        key = queue.popleft()
        for child in hard[key]:
            if affected.get(child) not in ('STALE','REVIEW_REQUIRED'):
                affected[child] = 'REVIEW_REQUIRED'
                queue.append(child)
    for key in list(affected):
        for other in soft[key]:
            affected.setdefault(other,'CHECK_IMPACT')
    return {k:max((nodes[k]['freshness'],v),key=STATES.index) for k,v in affected.items()}


def apply_change(base, changed, event, actor, reason):
    require(not (base/'baseline').exists(), 'Tạo phiên bản nháp mới trước khi đánh dấu')
    path = base/'registry.json'
    lock = base/'.registry.lock'
    with lock.open('x'):
        try:
            original = path.read_bytes()
            reg = json.loads(original)
            change = dict(id=event,actor=actor,reason=reason,changed=sorted(set(changed)))
            fields(change,'id actor reason')
            old = unique(reg['history']).get(event)
            if old:
                require(all(old.get(k)==v for k,v in change.items()),'ID sự kiện đã dùng')
                return old['after']
            delta = impact(reg, changed)
            nodes = unique(reg['artifacts'])
            before = {k:nodes[k]['freshness'] for k in delta}
            for key,state in delta.items():
                nodes[key]['freshness'] = state
            reg['history'].append(dict(**change,before=before,after=delta,at=datetime.now().astimezone().isoformat()))
            with tempfile.NamedTemporaryFile('w',dir=base,delete=False,encoding='utf8') as tmp:
                json.dump(reg,tmp,ensure_ascii=False,indent=2)
            try:
                require(path.read_bytes()==original,'Registry đã đổi')
                os.replace(tmp.name,path)
            finally:
                Path(tmp.name).unlink(missing_ok=True)
            return delta
        finally:
            lock.unlink()


def checksum(data):
    digest = hashlib.sha256()
    for name,raw in sorted(data.items()):
        digest.update(json.dumps([name,hashlib.sha256(raw).hexdigest()]).encode())
    return digest.hexdigest()


def source_spec(path):
    proc = subprocess.run([sys.executable,HERE/'spec_gate.py','verify',path],capture_output=True,text=True, encoding="utf-8")
    require(proc.returncode==0,proc.stderr)
    digest = proc.stdout.split()[-1]
    dossier = json.loads((path/'baseline/dossier.json').read_bytes())
    require((path/'baseline/checksum').read_text(encoding="utf-8").strip()==digest,'Spec đã đổi')
    return digest,dossier


def check_design(base,spec,data):
    def load(name):
        path=base/name
        require(path.resolve().is_relative_to(base.resolve()),'Tệp ngoài hồ sơ')
        data[name]=path.read_bytes()
        return json.loads(data[name])
    doc=load('design.json')
    require(isinstance(doc['omitted'],dict),'omitted cần là một object')
    reg=load('registry.json')
    nodes,_,_=graph(reg)
    digest,dossier=source_spec(spec)
    fields(doc,'scope_id version summary')
    require(doc['spec_digest']==digest and doc['scope_id']==dossier['metadata']['scope_id'],'Sai baseline đặc tả')
    require(ids(doc,'approvers'),'Thiếu người duyệt')
    decisions=unique(doc['decisions'])
    for row in decisions.values():
        fields(row,'choice rationale')
        level=authority(row['tags'])
        require(level not in ('phase_1','phase_2'),'Chuyển lại '+level)
        require(row['status']=='accepted','Còn quyết định mở '+row['id'])
        if level=='approval':
            fields(row,'by at confirmation_ref')
            time_of(row['at'])
            require(row['by'] in doc['approvers'],'Sai người duyệt quyết định')
    conditions=unique(doc['conditions'])
    for row in dossier['conditions']:
        if row['status']=='open':
            require(row['id'] in conditions,'Thiếu điều kiện chuyển tiếp '+row['id'])
            if row['due_phase']<=3:
                require(conditions[row['id']]['status']=='closed','Điều kiện Phase 3 chưa đạt')
    for row in conditions.values():
        if row['status']=='closed':
            fields(row,'evidence')
        else:
            require(row['status']=='open' and row['due_phase'] in (4,5,6,7),'Điều kiện chưa đạt')
            fields(row,'owner due pass_if fallback')
    spec_ids={r['id'] for group in dossier.values() if isinstance(group,list)
              for r in group if isinstance(r,dict) and 'id' in r}
    required={r['id'] for category in ('requirements','rules','nfr') for r in dossier[category]
              if category=='rules' or r['priority']=='must'}
    required.update(r['id'] for r in dossier['risks'] if r['level'] in ('HIGH','CRITICAL'))
    ac={row['id'] for row in dossier['acceptance']}
    tests=set()
    coverage=set()
    owners=set()
    for key,row in nodes.items():
        require(row['freshness']=='CURRENT' and row['status'] in ('ready','approved'),'Cần xem lại '+key)
        require(set(ids(row,'decision_ids'))<=decisions.keys(),'ADR chưa khai báo '+key)
        refs=set(ids(row,'refs'))
        require(refs<=spec_ids,'Sai tham chiếu '+key)
        raw_path=base/row['path']
        require(raw_path.resolve().is_relative_to((base/'artifacts').resolve()) and
                raw_path.resolve().is_relative_to(base.resolve()), 'Đường dẫn ngoài hồ sơ')
        if raw_path.suffix=='.json':
            content=load(row['path'])
            require(isinstance(content,dict) and any(content.values()),'Tài liệu rỗng '+key)
        else:
            data[row['path']]=raw_path.read_bytes()
            require(data[row['path']].strip(),'Tài liệu rỗng '+key)
        owner=row['owner_skill']
        owners.add(owner)
        if owner=='sdlc-test-design':
            require(raw_path.suffix=='.json','Test plan cần JSON')
            for case in unique(content['cases']).values():
                fields(case,'method given when expected')
                linked=set(ids(case,'acceptance_ids'))
                require(linked and linked<=ac and linked<=refs,'Sai liên kết ca kiểm thử')
                tests.update(linked)
        elif CATALOG[owner]['phase']==3 and owner!='sdlc-architecture-decision':
            coverage.update(refs)
        if owner=='sdlc-architecture-decision':
            require(ids(row,'decision_ids'),'ADR thiếu ID quyết định')
    require(required<=coverage,'Thiếu thiết kế '+str(sorted(required-coverage)))
    require(ac<=tests,'Thiếu test '+str(sorted(ac-tests)))
    available={key for key,row in CATALOG.items() if row['phase']==3} - {'sdlc-design','sdlc-design-review','sdlc-design-approval'}
    require(owners.isdisjoint(doc['omitted']) and doc['omitted'].keys()<=available,'Sai phần hoãn')
    for key in available-owners:
        fields(doc['omitted'],key)
    return doc


def gate(command, base, spec):
    if command=='verify':
        base=base/'baseline'
    elif command=='seal':
        require(not (base/'.registry.lock').exists(),'Đang sửa registry')
    data={}
    doc=check_design(base,spec,data)
    policy_bytes=(HERE.parent/'authority.json').read_bytes()
    if command=='verify':
        require((base/'authority.json').read_bytes()==policy_bytes,'Policy khác bản đã duyệt')
    data['authority.json']=policy_bytes
    digest=checksum(data)
    result=dict(digest=digest)
    if command=='check':
        return result
    data['review.json']=(base/'review.json').read_bytes()
    report=json.loads(data['review.json'])
    fields(report,'reviewer at')
    moment=time_of(report['at'])
    require(report['digest']==digest and report['status']=='PASS','Cần review lại')
    require(isinstance(report['findings'],list),'Sai findings')
    for finding in unique(report['findings']).values():
        fields(finding,'severity status evidence impact owner verification')
        if finding['status']!='closed':
            require(finding['severity'] in ('INFO','MINOR'),'Còn lỗi lớn')
    result['review_digest']=checksum(data)
    if command=='review':
        return result
    data['approval.json']=(base/'approval.json').read_bytes()
    receipt=json.loads(data['approval.json'])
    fields(receipt,'by at confirmation_ref')
    require(receipt['status']=='approved' and receipt['by'] in doc['approvers'],'Chưa có người duyệt hợp lệ')
    require(time_of(receipt['at'])>=moment,'Xác nhận trước review')
    for key in ('scope_id','version','spec_digest'):
        require(receipt[key]==doc[key],'Sai '+key)
    require(all(receipt[k]==v for k,v in result.items()),'Xác nhận không khớp nội dung')
    result['checksum']=checksum(data)
    if command=='verify':
        require((base/'checksum').read_text(encoding="utf-8").strip()==result['checksum'],'Baseline đã đổi')
        return result
    target=base/'baseline'
    if target.exists():
        require(gate('verify',base,spec)==result,'Đã có bản duyệt khác, tạo version mới')
        return result
    tmp=Path(tempfile.mkdtemp(dir=base))
    try:
        for name,raw in data.items():
            file=tmp/name
            file.parent.mkdir(parents=True,exist_ok=True)
            file.write_bytes(raw)
        (tmp/'checksum').write_text(result['checksum'], encoding="utf-8")
        require(all((base/name).read_bytes()==raw for name,raw in data.items() if name != "authority.json"),'Đầu vào vừa đổi')
        require(source_spec(spec)[0]==doc['spec_digest'],'Spec vừa đổi')
        os.rename(tmp,target)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    return result


def main():
    parser=argparse.ArgumentParser()
    commands=parser.add_subparsers(dest='command',required=True)
    for name in ('check','review','seal','verify'):
        cmd=commands.add_parser(name)
        cmd.add_argument('base',type=Path)
        cmd.add_argument('spec',type=Path)
    commands.add_parser('authority').add_argument('tags',nargs='+')
    commands.add_parser('registry').add_argument('base', type=Path)
    cmd=commands.add_parser('impact')
    cmd.add_argument('base',type=Path)
    cmd.add_argument('changed',nargs='+')
    cmd.add_argument('--apply',metavar='EVENT_ID')
    cmd.add_argument('--actor')
    cmd.add_argument('--reason')
    args=parser.parse_args()
    if args.command=='authority':
        return {'authority':authority(args.tags)}
    if args.command=='registry':
        reg=json.loads((args.base/'registry.json').read_bytes())
        nodes, hard, soft=graph(reg)
        return {key: dict(owner=row['owner_skill'], status=row['status'], freshness=row['freshness'],
                          consumed_by=hard[key], checked_by=soft[key]) for key,row in nodes.items()}
    if args.command=='impact':
        if args.apply:
            return apply_change(args.base,args.changed,args.apply,args.actor,args.reason)
        return impact(json.loads((args.base/'registry.json').read_bytes()),args.changed)
    return gate(args.command,args.base,args.spec)


if __name__=='__main__':
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError,AttributeError,IndexError) as error:
        sys.exit(f'BLOCKED: {error}')
