#!/usr/bin/env python3
"""Verify the first pinned RAC catalogue, package and verify public release assets."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ANCHOR = ROOT / 'manifests/first-catalogue.json'
ASSETS = ('catalogue.sqlite.zip', 'catalogue-report.zip', 'schema.sql', 'catalogue-manifest.json')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def file_record(path):
    return {'bytes': path.stat().st_size, 'sha256': sha(path)}


def validate_report(report, anchor):
    mpath = report / 'artifact-sha256.json'
    require(sha(mpath) == anchor['report_manifest_sha256'], 'Report manifest differs from independently retained reference')
    manifest = read_json(mpath)
    actual = {p.relative_to(report).as_posix() for p in report.rglob('*') if p.is_file()}
    require(actual == set(manifest) | {'artifact-sha256.json'}, 'Unexpected/missing report files')
    for name, digest in manifest.items():
        p = report / name
        require(not p.is_symlink() and p.resolve().is_relative_to(report.resolve()), 'Unsafe report path')
        require(sha(p) == digest, f'Report digest mismatch: {name}')
    require(sha(report / 'summary.json') == anchor['summary_sha256'], 'Unexpected summary hash')
    summary = read_json(report / 'summary.json')
    for k in ('status', 'counts', 'node_rows', 'database'):
        require(summary[k] == anchor[k], f'Summary mismatch: {k}')
    require(summary['commit'] == anchor['source_commit'], 'Wrong RAC source commit')
    require(summary['direct_rac_requests'] == 0, 'Unexpected direct RAC calls')
    return summary


def check_db(path, anchor, full=True):
    expected = anchor['database']
    require(path.is_file() and not path.is_symlink(), 'Database missing or symlinked')
    require(file_record(path) == {k: expected[k] for k in ('bytes', 'sha256')}, 'Database size or SHA-256 mismatch')
    with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        meta = dict(db.execute('SELECT key,value FROM meta'))
        require(meta['schema'] == anchor['schema_version'], 'Wrong schema')
        require(meta['source_commit'] == anchor['source_commit'], 'Wrong source commit')
        require(meta['status'] == anchor['status'], 'Wrong status')
        queries = {'components': "SELECT count(*) FROM nodes WHERE kind='component'", 'file_item': "SELECT count(*) FROM nodes WHERE kind='component' AND level IN ('file','item')", 'resources': 'SELECT count(*) FROM findings', 'mets': 'SELECT count(*) FROM digital_objects', 'mets_exact': "SELECT count(*) FROM digital_objects WHERE status='exact'", 'distinct_linked_components': 'SELECT count(DISTINCT node_id) FROM digital_objects', 'repaired_resources': "SELECT count(*) FROM findings WHERE xml_status='derived_repair'"}
        counts = {k: db.execute(q).fetchone()[0] for k, q in queries.items()}
        require(counts == anchor['counts'], 'Database counts differ')
        require(db.execute('SELECT count(*) FROM nodes').fetchone()[0] == anchor['node_rows'], 'Node count differs')
        rows = db.execute('''SELECT n.aspace_uri FROM nodes n JOIN catalogue_fts ON catalogue_fts.rowid=n.id
            WHERE catalogue_fts MATCH ? AND n.aid=? AND n.component_id=?
            AND EXISTS (SELECT 1 FROM containers c WHERE c.node_id=n.id AND c.type='box' AND c.value='13')
            AND EXISTS (SELECT 1 FROM containers c WHERE c.node_id=n.id AND c.type='folder' AND c.value='197')''', ('"Minutes"', 'FA057.xml', '5fd0bffdc2df4543a674388d8ac7baab')).fetchall()
        require(rows == [('/repositories/2/archival_objects/66306',)], 'Known FTS/signature result missing or ambiguous')
        if full:
            require(db.execute('PRAGMA integrity_check').fetchall() == [('ok',)], 'SQLite integrity_check failed')
            require(db.execute('PRAGMA foreign_key_check').fetchone() is None, 'Foreign key check failed')
        schema = '\n\n'.join(r[0].rstrip(';') + ';' for r in db.execute("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' AND (name NOT LIKE 'catalogue_fts_%' OR name='catalogue_fts') ORDER BY CASE type WHEN 'table' THEN 0 ELSE 1 END,rowid")) + '\n'
    return {'meta': meta, 'counts': counts, 'node_rows': anchor['node_rows'], 'sqlite_version': sqlite3.sqlite_version, 'signature_fts': 'ok', 'sqlite_integrity': 'ok' if full else 'not_run', 'foreign_keys': 'ok' if full else 'not_run'}, schema


def check_fts_copy(path):
    # FTS5 external-content integrity-check is a special INSERT; never modify release original.
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        cp = Path(tmp) / 'fts-check.sqlite'
        shutil.copyfile(path, cp)
        with closing(sqlite3.connect(cp)) as db:
            db.execute("INSERT INTO catalogue_fts(catalogue_fts,rank) VALUES('integrity-check',1)")
            db.rollback()
    return 'ok'


def zip_files(path, entries):
    with zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        for p, name in entries:
            z.write(p, name)
    require(path.stat().st_size < 2 * 1024**3, 'Asset exceeds GitHub single-file release limit')


def extract_checked(path, dest, expected_names=None):
    dest.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)), 'Duplicate ZIP paths')
        if expected_names is not None:
            require(set(names) == set(expected_names), 'Unexpected ZIP paths')
        for info in z.infolist():
            p = dest / info.filename
            require(not info.is_dir() and p.resolve().is_relative_to(dest.resolve()) and not (info.external_attr >> 16 & 0o170000) == 0o120000, 'Unsafe ZIP entry')
            p.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, p.open('xb') as dst:
                shutil.copyfileobj(src, dst, 1024*1024)


def validate_run(run, anchor):
    require(run['id'] == anchor['run_id'] and run['run_attempt'] == anchor['run_attempt'], 'Unexpected source run')
    require(run['head_repository']['full_name'] == anchor['source_repository'], 'Unexpected source repository')
    require(run['path'] == anchor['workflow_path'] and run['head_branch'] == 'main' and run['event'] == 'workflow_dispatch', 'Unexpected workflow/branch/event')
    require(run['status'] == 'completed' and run['conclusion'] == 'success', 'Source workflow not successful')
    require(run['head_sha'] == anchor['toolkit_commit'], 'Wrong toolkit source commit')


def prepare(index, report, run_path, out, anchor):
    run = read_json(run_path)
    validate_run(run, anchor)
    validate_report(report, anchor)
    require({p.name for p in index.iterdir()} == {'catalogue.sqlite', 'database-manifest.json'}, 'Unexpected index files')
    manifest = read_json(index / 'database-manifest.json')
    require(manifest == {'source_commit': anchor['source_commit'], **anchor['database']}, 'Index manifest mismatch')
    db_path = index / 'catalogue.sqlite'
    checks, schema = check_db(db_path, anchor)
    checks['fts_external_content_integrity'] = check_fts_copy(db_path)
    out.mkdir(parents=True, exist_ok=False)
    zip_files(out / ASSETS[0], [(db_path, 'catalogue.sqlite')])
    zip_files(out / ASSETS[1], [(p, p.relative_to(report).as_posix()) for p in sorted(report.rglob('*')) if p.is_file()])
    (out / 'schema.sql').write_text(schema, encoding='utf-8')
    result = {**anchor, 'toolkit_commit': run['head_sha'], 'source_run_url': f"https://github.com/{anchor['source_repository']}/actions/runs/{anchor['run_id']}", 'upstream': 'https://github.com/RockefellerArchiveCenter/data', 'upstream_data_license': 'CC0-1.0', 'checks': checks, 'assets': {name: file_record(out / name) for name in ASSETS[:-1]}}
    dump(out / ASSETS[-1], result)
    (out / 'SHA256SUMS.txt').write_text(''.join(f'{sha(out/name)}  {name}\n' for name in ASSETS), encoding='utf-8')
    # Verify the packaged bytes once before any upload, not just the input DB.
    verify(out, out.parent / 'package-check', anchor, full=False)
    print(json.dumps(result, indent=2))


def verify(assets, work, anchor, full=True):
    manifest = read_json(assets / ASSETS[-1])
    for k, value in anchor.items():
        require(manifest[k] == value, f'Release anchor mismatch: {k}')
    require(set(manifest['assets']) == set(ASSETS[:-1]), 'Unexpected release asset manifest')
    sums = (assets / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
    require(sums == [f'{sha(assets/name)}  {name}' for name in ASSETS], 'Release SHA256SUMS mismatch')
    for name in ASSETS[:-1]:
        require(file_record(assets/name) == manifest['assets'][name], f'Release asset mismatch: {name}')
    work.mkdir(parents=True, exist_ok=False)
    extract_checked(assets/ASSETS[0], work/'index', ['catalogue.sqlite'])
    # The report archive is pinned by its original manifest, not by ZIP bytes alone.
    extract_checked(assets/ASSETS[1], work/'report')
    validate_report(work/'report', anchor)
    checks, schema = check_db(work/'index/catalogue.sqlite', anchor, full)
    require((assets/'schema.sql').read_text(encoding='utf-8') == schema, 'Schema export differs')
    if full:
        checks['fts_external_content_integrity'] = check_fts_copy(work/'index/catalogue.sqlite')
    dump(work/'verification.json', checks)
    print(json.dumps(checks, indent=2))
    return checks


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    a = sub.add_parser('prepare')
    for key in ('index','report','run','out'): a.add_argument('--'+key, type=Path, required=True)
    b = sub.add_parser('verify')
    for key in ('assets','work'): b.add_argument('--'+key, type=Path, required=True)
    args = p.parse_args(); anchor = read_json(ANCHOR)
    if args.command == 'prepare': prepare(args.index,args.report,args.run,args.out,anchor)
    else: verify(args.assets,args.work,anchor)


if __name__ == '__main__':
    main()
