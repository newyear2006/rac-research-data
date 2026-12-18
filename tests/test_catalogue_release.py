import contextlib
import io
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import catalogue_release as c


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)
        self.index=self.root/'index'; self.index.mkdir(); self.report=self.root/'report'; self.report.mkdir()
        self.db=self.index/'catalogue.sqlite'; self.anchor=c.read_json(c.ANCHOR)
        self.anchor['counts']={'components':1,'file_item':1,'resources':1,'mets':1,'mets_exact':1,'distinct_linked_components':1,'repaired_resources':0}; self.anchor['node_rows']=2; self.anchor['status']='complete'
        with contextlib.closing(sqlite3.connect(self.db)) as db:
            db.executescript((Path(__file__).parent/'schema-fixture.sql').read_text())
            db.executemany('INSERT INTO meta VALUES (?,?)',[('schema','1'),('source_commit',self.anchor['source_commit']),('status','complete')]); db.execute("INSERT INTO findings VALUES ('FA057.xml','blob','raw','parsed','original','exact','FA057.xml',1)")
            values=[(1,'FA057.xml',None,'resource',None,'resource','Commission','','','','','','',None,None,None,'','','','{}','[]'),(2,'FA057.xml',1,'component','5fd0bffdc2df4543a674388d8ac7baab','file','Minutes','Commission','','','','','1909-1914',1909,1914,'/repositories/2/archival_objects/66306','Box 13 Folder 197','13','197','{}','[]')]
            db.executemany('INSERT INTO nodes VALUES ('+','.join('?'*21)+')', values); db.executemany('INSERT INTO containers VALUES (2,2,?,?)',[('box','13'),('folder','197')]); db.execute("INSERT INTO digital_objects VALUES ('mets/example.xml','blob','digital','FA057.xml','5fd0bffdc2df4543a674388d8ac7baab','FA057.xml','Minutes','exact',2)"); db.execute("INSERT INTO catalogue_fts(catalogue_fts) VALUES('rebuild')"); db.commit()
        self.anchor['database']={'file':'catalogue.sqlite',**c.file_record(self.db)}
        c.dump(self.index/'database-manifest.json',{'source_commit':self.anchor['source_commit'],**self.anchor['database']})
        c.dump(self.report/'summary.json',{**self.anchor,'commit':self.anchor['source_commit'],'direct_rac_requests':0}); (self.report/'report.md').write_text('fixture')
        c.dump(self.report/'artifact-sha256.json',{p.name:c.sha(p) for p in self.report.iterdir()}); self.anchor['report_manifest_sha256']=c.sha(self.report/'artifact-sha256.json'); self.anchor['summary_sha256']=c.sha(self.report/'summary.json')
        self.run=self.root/'run.json'; c.dump(self.run,{'id':self.anchor['run_id'],'run_attempt':1,'head_repository':{'full_name':self.anchor['source_repository']},'path':self.anchor['workflow_path'],'head_branch':'main','event':'workflow_dispatch','status':'completed','conclusion':'success','head_sha':self.anchor['toolkit_commit']})

    def test_roundtrip(self):
        with contextlib.redirect_stdout(io.StringIO()):
            c.prepare(self.index,self.report,self.run,self.root/'assets',self.anchor)
            result=c.verify(self.root/'assets',self.root/'external',self.anchor)
        self.assertEqual(result['fts_external_content_integrity'],'ok'); self.assertEqual(c.sha(self.db),self.anchor['database']['sha256'])
    def test_bad_db(self):
        with self.db.open('ab') as f: f.write(b'bad')
        with self.assertRaisesRegex(ValueError,'SHA-256'): c.check_db(self.db,self.anchor)
    def test_bad_report(self):
        (self.report/'report.md').write_text('changed')
        with self.assertRaisesRegex(ValueError,'Report digest'): c.validate_report(self.report,self.anchor)
    def test_wrong_run(self):
        run=c.read_json(self.run); run['head_sha']='0'*40
        with self.assertRaisesRegex(ValueError,'source commit'): c.validate_run(run,self.anchor)
    def test_failed_run(self):
        run=c.read_json(self.run); run['conclusion']='failure'
        with self.assertRaisesRegex(ValueError,'not successful'): c.validate_run(run,self.anchor)
    def test_wrong_count(self):
        self.anchor['node_rows']=3
        with self.assertRaisesRegex(ValueError,'Node count'): c.check_db(self.db,self.anchor)
    def test_zip_traversal(self):
        p=self.root/'bad.zip'
        with zipfile.ZipFile(p,'w') as z: z.writestr('../outside','bad')
        with self.assertRaisesRegex(ValueError,'Unsafe ZIP'): c.extract_checked(p,self.root/'extract')
        self.assertFalse((self.root/'outside').exists())
    def test_release_tamper(self):
        with contextlib.redirect_stdout(io.StringIO()): c.prepare(self.index,self.report,self.run,self.root/'assets',self.anchor)
        with (self.root/'assets/schema.sql').open('a') as f: f.write('-- altered')
        with self.assertRaisesRegex(ValueError,'SHA256SUMS'): c.verify(self.root/'assets',self.root/'external',self.anchor)


if __name__=='__main__': unittest.main()
