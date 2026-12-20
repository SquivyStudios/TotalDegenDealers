import publish as p
import tempfile, shutil
from pathlib import Path
g=p.git
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    repo=root/'origin.git'
    g(root,'init','--bare','-b','main',str(repo))
    d=root/'test'
    g(root,'clone',str(repo),str(d))
    site=Path(__file__).resolve().parent/'site'
    f=p.local(site)
    for n,data in f.items():
        (d/n).parent.mkdir(exist_ok=True)
        (d/n).write_bytes(data)
    (d/'README.md').write_text('keep')
    g(d,'add','.')
    g(d,'commit','-m','base')
    g(d,'push','origin','main')
    p.BASE=g(d,'rev-parse','HEAD')
    assert not p.publish(d,f,'9.0.1','unchanged')
    updated=dict(f)
    updated['index.html']+=b'\n<!-- test -->'
    assert not p.publish(d,updated,'9.0.1','cancel',lambda _: '')
    assert p.publish(d,updated,'9.0.1','test',lambda _: 'PUBLISH 9.0.1')
    assert p.release(d)=='9.0.1'
    try:p.publish(d,f,'9.0.1','duplicate')
    except ValueError:pass
    else:raise AssertionError
    assert p.publish(d,p.snapshot(d,p.BASE),'9.0.2','Restore v9.0.0',lambda _: 'PUBLISH 9.0.2')
    assert p.snapshot(d,'HEAD')==f and g(d,'show','HEAD:README.md')=='keep'
    assert p.snapshot(d,'refs/tags/v9.0.1')==updated
    assert p.current(d)==g(d,'rev-parse','HEAD')
    def race(_):
        g(repo,'update-ref','refs/heads/main',p.BASE)
        return 'PUBLISH 9.0.3'
    try:p.publish(d,updated,'9.0.3','race',race)
    except ValueError as err:assert 'Main changed' in str(err)
    else:raise AssertionError
    print('PASS',len(f),'files, no-op, cancellation, release, duplicate, rollback, history, concurrent update')
