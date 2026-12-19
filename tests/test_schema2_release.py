import hashlib,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import schema2_release as r

class ReleaseTests(unittest.TestCase):
    def test_run_pin(self):
        p=r.load(r.PIN)
        run=dict(id=p['run_id'],run_attempt=1,head_sha=p['toolkit_commit'],head_branch='main',event='workflow_dispatch',path=p['workflow_path'],status='completed',conclusion='success',repository={'full_name':p['source_repository']})
        r.check_run(run,p)
        for key,value in [('run_attempt',2),('head_sha','0'*40),('conclusion','failure')]:
            with self.assertRaises(ValueError): r.check_run({**run,key:value},p)
    def test_unpack(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t); data=b'example'; archive=t/'a.zip'
            with zipfile.ZipFile(archive,'w') as z:z.writestr('catalogue.sqlite',data)
            pin={'database':{'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()},'assets':{'catalogue.sqlite.zip':{'bytes':archive.stat().st_size,'sha256':r.digest(archive)}}}
            r.unpack(archive,t/'db',pin);self.assertEqual((t/'db').read_bytes(),data)
            pin['database']['sha256']='0'*64
            with self.assertRaises(ValueError):r.unpack(archive,t/'bad',pin)
            with zipfile.ZipFile(archive,'a') as z:z.writestr('unexpected',data)
            pin['assets']['catalogue.sqlite.zip']={'bytes':archive.stat().st_size,'sha256':r.digest(archive)}
            with self.assertRaises(ValueError):r.unpack(archive,t/'extra',pin)
    def test_evidence_tamper(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);(t/'schema2-evidence.json').write_text('{}')
            with self.assertRaises(ValueError):r.check_evidence(t,t,{'validation_evidence_sha256':{'schema2-evidence.json':'0'*64}})
