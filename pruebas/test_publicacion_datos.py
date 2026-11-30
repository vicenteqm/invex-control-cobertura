import sys,json,tempfile,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'python'))
from publicacion_datos import publish_files

def data(hour):return 'window.INVEX_DATA = '+json.dumps({'period':'2026-11','updatedAt':f'2026-11-30T{hour:02}:00:00+00:00'})+';'

class PublishTests(unittest.TestCase):
    def git(self,root,*args):return subprocess.check_output(['git',*args],cwd=root,stderr=subprocess.DEVNULL,text=True).strip()
    def setup_repos(self,folder):
        base=Path(folder);remote=base/'remote.git';self.git(base,'init','--bare','--initial-branch=main',str(remote))
        local=base/'local';self.git(base,'clone',str(remote),str(local))
        self.identity(local);(local/'sitio').mkdir();(local/'sitio/data.js').write_text(data(10));(local/'theme.txt').write_text('original');(local/'local.txt').write_text('original')
        self.git(local,'add','.');self.git(local,'commit','-m','base');self.git(local,'push','origin','main')
        other=base/'other';self.git(base,'clone',str(remote),str(other));self.identity(other)
        (local/'sitio/data.js').write_text(data(12));self.git(local,'add','sitio/data.js');self.git(local,'commit','-m','local pending data')
        (local/'local.txt').write_text('private working changes')
        (other/'theme.txt').write_text('remote christmas');self.git(other,'add','theme.txt');self.git(other,'commit','-m','remote design');self.git(other,'push','origin','main')
        return local,other
    def identity(self,root):
        self.git(root,'config','user.name','Test');self.git(root,'config','user.email','test@example.invalid')
    def test_diverged_local_commit_and_dirty_files_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            local,other=self.setup_repos(directory);head=self.git(local,'rev-parse','HEAD')
            commit=publish_files(local,['sitio/data.js'])
            self.assertEqual(self.git(local,'rev-parse','HEAD'),head)
            self.assertEqual((local/'local.txt').read_text(),'private working changes')
            self.assertEqual(self.git(local,'show',commit+':theme.txt'),'remote christmas')
            self.assertIn('T12:00',self.git(local,'show',commit+':sitio/data.js'))
            self.assertEqual(self.git(local,'diff','--cached','--name-only'),'')
    def test_racing_push_retries_without_losing_remote_source(self):
        with tempfile.TemporaryDirectory() as directory:
            local,other=self.setup_repos(directory);real=subprocess.run;pushes=[]
            def race(command,*args,**kwargs):
                if command[:2]==['git','push'] and command[-1]=='HEAD:main':
                    pushes.append(1)
                    if len(pushes)==1:
                        (other/'race.txt').write_text('preserve this')
                        self.git(other,'add','race.txt');self.git(other,'commit','-m','race');self.git(other,'push','origin','main')
                return real(command,*args,**kwargs)
            with patch('publicacion_datos.subprocess.run',side_effect=race):commit=publish_files(local,['sitio/data.js'])
            self.assertEqual(len(pushes),2);self.assertEqual(self.git(local,'show',commit+':race.txt'),'preserve this')
    def test_newer_remote_cut_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            local,other=self.setup_repos(directory)
            (other/'sitio/data.js').write_text(data(13));self.git(other,'add','sitio/data.js');self.git(other,'commit','-m','newer data');self.git(other,'push','origin','main')
            with self.assertRaisesRegex(ValueError,'corte más reciente'):publish_files(local,['sitio/data.js'])
