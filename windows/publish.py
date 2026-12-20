"""Squivy Studios Windows Publisher 1.0.0. Python 3.9+, Git and GitHub CLI."""
import hashlib, json, os, re, shutil, subprocess, tempfile, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = "SquivyStudios/TotalDegenDealers"
REMOTE = "https://github.com/" + REPO + ".git"
URL = "https://squivystudios.github.io/TotalDegenDealers/"
BASE = "6261ee025846bab9764be37f33eecbccd722529c"
META = "tdd-release.json"
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
REF = re.compile(r'\./(assets/[a-zA-Z0-9_-]+-[0-9a-f]{10}\.(?:webp|png))')

def git(d,*args,binary=False):
    cmd=['git','-c','credential.helper=','-c','credential.helper=!gh auth git-credential',
         '-c','core.autocrlf=false','-c','user.name=SquivyStudios',
         '-c','user.email=353691319+SquivyStudios@users.noreply.github.com',*args]
    data=subprocess.check_output(cmd,cwd=d,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'))
    return data if binary else data.decode().strip()

def check(test,msg):
    if not test: raise ValueError(msg)

def bundle(read):
    page=read('index.html')
    check(b'Total Degen Dealers' in page and b'squivystudios' in page.lower(), 'Wrong game or publisher')
    names=set(REF.findall(page.decode('utf8')))
    check(names and len(names)==len(set(re.findall(r'\./(assets/[^"\s\x27]+)',page.decode()))),'Unsupported asset path')
    files={'index.html':page,'.nojekyll':b''}
    for name in sorted(names):
        data=read(name)
        check(hashlib.sha256(data).hexdigest()[:10]==name.rsplit('-',1)[1][:10],'Asset mismatch: '+name)
        files[name]=data
    return files

def local(folder):
    def read(name):
        p=(folder/name).resolve()
        check(folder.resolve() in p.parents,'Asset outside site')
        return p.read_bytes()
    return bundle(read)

def snapshot(d,ref):
    return bundle(lambda n:git(d,'show',ref+':'+n,binary=True))

def release(d):
    head=git(d,'rev-parse','HEAD')
    if head==BASE:return '9.0.0'
    data=json.loads((d/META).read_text())
    v=data['version']
    check(VERSION.fullmatch(v) and git(d,'rev-parse','refs/tags/v'+v)==head,'Unrecognized main commit. Review manually.')
    return v

def current(d):
    return git(d,'ls-remote','origin','refs/heads/main').split()[0]

def publish(d,files,v,source,confirm=input):
    head=git(d,'rev-parse','HEAD')
    old=release(d)
    check(current(d)==head,'Main changed. Restart and review.')
    before=snapshot(d,head)
    if before==files:
        print('Identical build. No changes pushed.')
        return False
    check(VERSION.fullmatch(v) and tuple(map(int,v.split('.')))>tuple(map(int,old.split('.'))),'Enter a higher major.minor.patch version.')
    check(not git(d,'tag','-l','v'+v),'Version already exists.')
    changes={n for n in files if files[n]!=before.get(n)}
    removed=set(before)-set(files)
    print(REPO,'main',old,'->',v,source)
    for n in sorted(changes|removed):print('-' if n in removed else '+',n)
    if confirm('Type PUBLISH '+v+' to proceed: ').strip()!='PUBLISH '+v:
        print('Cancelled.');return False
    for n in removed: (d/n).unlink()
    for n in changes:
        p=d/n
        check(not p.is_symlink() and d.resolve() in p.resolve().parents,'Unsafe destination')
        check(n in before or not p.exists() or p.read_bytes()==files[n],'Unrelated file conflict')
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(files[n])
    check(not (d/META).is_symlink(),'Unsafe manifest')
    info=dict(version=v,previous=head,source=source,sha256={k:hashlib.sha256(x).hexdigest() for k,x in files.items()})
    (d/META).write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
    git(d,'add','--',META,'.nojekyll',*sorted(changes|removed))
    git(d,'commit','-m','Release v'+v+' - '+source)
    check(snapshot(d,'HEAD')==files,'Committed build differs from input')
    tag='v'+v
    git(d,'tag',tag)
    check(current(d)==head,'Main changed during review. Restart.')
    git(d,'push','--atomic','origin','HEAD:refs/heads/main','refs/tags/'+tag)
    print('Pushed',tag,git(d,'rev-parse','HEAD'))
    return True

def verify(files):
    for _ in range(48):
        try:
            with urllib.request.urlopen(URL,timeout=10) as r:
                if r.read()==files['index.html']:break
        except OSError:pass
        time.sleep(5)
    else:raise RuntimeError('Pages is not verified yet. Check GitHub Actions.')
    for n,data in files.items():
        if n.startswith('assets/'):
            with urllib.request.urlopen(URL+n,timeout=20) as r:check(r.read()==data,'Live asset mismatch '+n)
    print('Verified',URL)

def main():
    print('Squivy Studios Publisher 1.0.0 |',REPO,'| main')
    for exe in ['git','gh']:check(shutil.which(exe),'Install '+exe+' first. See Readme.txt.')
    user=subprocess.check_output(['gh','api','--hostname','github.com','user','--jq','.login'],text=True).strip()
    check(user.lower()=='squivystudios','Switch GitHub CLI to SquivyStudios.')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)/'repo'
        git(tmp,'clone','--branch','main','--single-branch',REMOTE,str(d))
        git(d,'fetch','origin','--tags')
        check(git(d,'remote','get-url','--push','origin')==REMOTE,'Unexpected push URL')
        old=release(d)
        print('Current release',old)
        print(git(d,'log','-12','--format=%h %ad %s','--date=short'))
        print('Available versions: 9.0.0',git(d,'tag','-l','v*','--sort=-version:refname'))
        action=input('[D] Download current build  [P] Publish  [R] Roll back  [V] Verify live  [Enter] Exit: ').strip().upper()
        if action=='D':
            folder=ROOT/'site'
            folder.mkdir()
            for n,data in snapshot(d,'HEAD').items():
                (folder/n).parent.mkdir(exist_ok=True)
                (folder/n).write_bytes(data)
            print('Downloaded to',folder);return
        if action=='V':verify(snapshot(d,'HEAD'));return
        if action=='R':
            target=input('Restore which version (example 9.0.0)? ').strip()
            check(VERSION.fullmatch(target),'Invalid version')
            ref=BASE if target=='9.0.0' else 'refs/tags/v'+target
            git(d,'merge-base','--is-ancestor',ref,'HEAD')
            files=snapshot(d,ref)
            source='Restore v'+target
        elif action=='P':
            files=local(ROOT/'site')
            if files==snapshot(d,'HEAD'):print('Already current. No changes.');return
            source=input('Short public change note: ').strip()
            check(0<len(source)<=160,'Write a 1-160 character change note.')
        else:return
        if publish(d,files,input('New version above '+old+' (major.minor.patch): ').strip(),source):
            print('Waiting for GitHub Pages. If interrupted, select V later.')
            verify(files)

if __name__=='__main__':
    try:main()
    except (Exception,KeyboardInterrupt) as error:
        print('Stopped.',error)
        print('Check https://github.com/'+REPO+'/commits/main before retrying.')
        raise SystemExit(1)
