#!/usr/bin/env python3
"""Verify and promote the reviewed candidate without regenerating the database."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import zipfile
from contextlib import closing

PIN = Path(__file__).resolve().parents[1] / 'manifests/schema2-catalogue.json'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def checked(path, expected):
    require(path.stat().st_size == expected['bytes'] and digest(path) == expected['sha256'], f'Asset mismatch: {path.name}')


def check_run(run, pin):
    expected = dict(id=pin['run_id'], run_attempt=pin['run_attempt'], head_sha=pin['toolkit_commit'], head_branch='main', event='workflow_dispatch', path=pin['workflow_path'], status='completed', conclusion='success')
    require(all(run.get(k)==v for k,v in expected.items()) and run.get('repository',{}).get('full_name')==pin['source_repository'], 'Unexpected or unsuccessful source run')


def check_evidence(package, evidence, pin):
    for name, sha in pin['validation_evidence_sha256'].items():
        require(digest(evidence/name)==sha, f'Evidence mismatch: {name}')
    candidate=load(package/'candidate-manifest.json')
    require(candidate==load(evidence/'schema2-evidence.json')['candidate'], 'Candidate manifest differs from reviewed evidence')
    for key in ('schema_version','source_commit','status','node_rows','database','assets','checks','derived_from','search_coverage','toolkit_commit'):
        require(candidate[key]==pin[key], f'Candidate pin mismatch: {key}')
    require(candidate['tag']=='catalogue-schema2-preview' and candidate['publication_status']=='candidate_not_published', 'Not the reviewed preview')
    client=load(evidence/'three-client.json'); browser=load(evidence/'date-browser.json')
    require(client['status']==browser['status']=='passed' and client['toolkitCommit']==pin['toolkit_commit'] and client['databaseUnchanged'] is True and client['catalogue']['database_sha256']==pin['database']['sha256'] and len(client['queries'])==19 and client['exchange']['directions']==6 and browser['offline']['reopened'] is True and not browser['offline']['pageErrors'], 'Client validation incomplete')


def unpack(archive, dest, pin):
    checked(archive,pin['assets']['catalogue.sqlite.zip'])
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist()
        require(len(entries)==1 and entries[0].filename=='catalogue.sqlite' and entries[0].file_size==pin['database']['bytes'], 'Unexpected ZIP inventory')
        with z.open(entries[0]) as src,dest.open('xb') as dst:
            shutil.copyfileobj(src,dst,1024*1024)
    checked(dest,pin['database'])


def inspect(path,pin,evidence):
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        require(db.execute('PRAGMA integrity_check').fetchall()==[('ok',)], 'SQLite integrity failed')
        require(db.execute('PRAGMA foreign_key_check').fetchone() is None,'Foreign key check failed')
        require(dict(db.execute('SELECT key,value FROM meta'))==pin['checks']['meta'],'Database meta mismatch')
        orders={'findings':'aid','nodes':'id','containers':'node_id,source_id,type,value','digital_objects':'path'}
        require(set(evidence['core'])==set(orders),'Incomplete core evidence')
        for table,order in orders.items():
            h=hashlib.sha256(); count=0
            for row in db.execute(f'SELECT * FROM {table} ORDER BY {order}'):
                h.update(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode('utf-8')+b'\n'); count+=1
            require({'rows':count,'sha256':h.hexdigest()}==evidence['core'][table],f'Core digest mismatch: {table}')
        require(db.execute('SELECT count(*) FROM archival_date_fields').fetchone()[0]==evidence['date_counts']['fields'],'Date field count mismatch')
        # External-content integrity was checked by the candidate workflow before packaging.
        for name in ('catalogue_fts','catalogue_extra_fts','catalogue_mets_fts'):
            db.execute(f'SELECT count(*) FROM {name} WHERE {name} MATCH ?',('Kennedy',)).fetchone()
        shadows={row[1] for row in db.execute('PRAGMA table_list') if row[2]=='shadow'}
        schema='\n\n'.join(sql+';' for name,sql in db.execute("SELECT name,sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY rowid") if name not in shadows)+'\n'
    checked(path,pin['database'])
    return schema


def prepare(package,evidence,run,out,pin):
    check_run(run,pin); check_evidence(package,evidence,pin)
    archive=package/'catalogue.sqlite.zip'
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'catalogue.sqlite'; unpack(archive,path,pin)
        schema=inspect(path,pin,load(evidence/'schema2-evidence.json'))
    out.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(archive,out/archive.name); checked(out/archive.name,pin['assets'][archive.name])
    (out/'schema.sql').write_text(schema,encoding='utf-8')
    with zipfile.ZipFile(out/'schema2-validation.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
        for name in sorted(pin['validation_evidence_sha256']): z.write(evidence/name,name)
        z.writestr('source-run.json',json.dumps(run,indent=2)+'\n')
    # The release manifest is the exact reviewed client pin, not a mutable latest pointer.
    shutil.copyfile(PIN,out/'catalogue-manifest.json')
    (out/'SHA256SUMS.txt').write_text(''.join(f'{digest(p)}  {p.name}\n' for p in sorted(out.iterdir())),encoding='utf-8')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('package','evidence','run','out'): p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args(); prepare(a.package,a.evidence,load(a.run),a.out,load(PIN))


if __name__=='__main__': main()
