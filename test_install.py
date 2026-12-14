"""Exercise the installer in an isolated home without changing any real agent settings."""
import os,sys,subprocess,tempfile,zipfile
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else 'dj-music-cleanup').resolve()
with tempfile.TemporaryDirectory() as tmp:
    home=Path(tmp)
    def run(*args,menu='',ok=True):
        proc=subprocess.run([sys.executable,str(root/'scripts/install.py'),*args],cwd=tmp,env={**os.environ,'HOME':tmp,'USERPROFILE':tmp},input=menu,text=True,capture_output=True)
        assert (proc.returncode==0)==ok,proc.stderr
    run(menu='1 2 3 4 5 6 7 8 9 10\n')
    assert len(list(home.rglob('SKILL.md')))==8
    with zipfile.ZipFile(home/(root.name+'.zip')) as z:
        assert len(z.namelist())==6 and root.name+'/scripts/rekordbox.py' in z.namelist() and z.testzip() is None
        for f in z.namelist():assert z.read(f)==(root.parent/f).read_bytes()
    run('claude-code',ok=False)
    run('claude-code','gemini','antigravity','codex','--project','test')
    assert len(list((home/'test').rglob('SKILL.md')))==2
    for f in home.rglob('SKILL.md'):assert f.read_bytes()==(root/'SKILL.md').read_bytes()
    print(root.name,'passed')
