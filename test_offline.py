"""Run with python3 -B test_offline.py. Uses a synthetic playlist and temporary files."""
import json,sys,tempfile,subprocess
from pathlib import Path
skill=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'dj-music-cleanup'
sys.path.insert(0,str(skill/'scripts'))
import dj
with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)
    root=base/'tracks';root.mkdir()
    f=root/'sample.mp3';f.write_bytes(b'test fixture')
    cfg=json.load(open(skill/'profile.json'))
    cfg.update(folder=str(root),original_mix_genres=['House','Trance'],genre_map={'Trance (Main)':'Trance (Main Floor)'})
    assert dj.clean('A Jr.','A Jr – Track (Official Audio)','Deep House',cfg)==('Track (Original Mix)','Deep House')
    assert dj.clean('A','Track - A','Trance (Main)',cfg)==('Track (Original Mix)','Trance (Main Floor)')
    assert dj.clean('A','Track (A Remix)','House',cfg)[0]=='Track (A Remix)'
    assert dj.clean('A','Track (Extended)','House',cfg)[0]=='Track (Extended)'
    dj.save(base/'prefs',cfg);dj.PROFILE=base/'profile'
    dj.main(['setup',base/'prefs'])
    uid='12345678ABCDEF00'
    writes=[]
    def mock(body):
        if sys.platform=='darwin':
            subprocess.run(['osacompile','-o',str(base/'test.scpt'),'-'],input='tell application "/System/Applications/Music.app"\n'+body+'\nend tell',text=True,check=True)
        if 'return verified' in body:
            writes.append(body);return uid
        title='Track (Original Mix)' if writes else 'Track - A'
        return '\t'.join([uid,'2025-1-2',str(f),'A',title,'House',''])
    dj.music=mock
    plan=base/'plan'
    dj.main(['preview',plan,'2025-01-02'])
    try:dj.main(['apply',plan,base/'backup','wrong'])
    except ValueError:pass
    else:raise AssertionError('stale approval')
    assert not writes
    dj.main(['apply',plan,base/'backup',dj.digest(plan)])
    assert len(writes)==1 and (base/'backup'/(uid+'.mp3')).read_bytes()==f.read_bytes()
    assert 'set name of t to "Track (Original Mix)"' in writes[0]
    print('Offline tests passed')
