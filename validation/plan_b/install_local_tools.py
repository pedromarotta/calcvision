"""Download only missing C3 tools from already-installed package index, checksum verified.
Does not modify Arduino15 or global configuration. GPL-3.0-only.
"""
import hashlib,json,pathlib,subprocess,tarfile,zipfile
root=pathlib.Path(__file__).resolve().parent/'build'/'tools'
root.mkdir(parents=True,exist_ok=True)
p=json.load(open(pathlib.Path.home()/'Library/Arduino15/package_esp32_index.json'))['packages'][0]
for name,version in [('esp-rv32','2512'),('esp32c3-libs','4.0.0')]:
    tool=next(t for t in p['tools'] if t['name']==name and t['version']==version)
    s=next(s for s in tool['systems'] if s['host']=='arm64-apple-darwin')
    archive=root/s['archiveFileName']
    print('Download',name,flush=True)
    if not archive.exists() or archive.stat().st_size != int(s['size']):subprocess.run(['curl','--fail','--location','--continue-at','-','--max-time','50','--output',str(archive),s['url']],check=True)
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==s['checksum'].split(':')[1]
    dest=root/name;dest.mkdir(exist_ok=True)
    if (dest/'.complete').exists():continue
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as z:z.extractall(dest)
    else:
        with tarfile.open(archive) as t:
            for member in t:
                parts=pathlib.PurePosixPath(member.name).parts
                if "picolibc" in parts:continue
                if any(x.startswith("rv32") and x!="rv32imc_zicsr_zifencei" for x in parts):continue
                target=dest/member.name
                if member.isfile() and target.exists() and target.stat().st_size==member.size:continue
                t.extract(member,dest,filter='data')
    (dest/'.complete').touch()
    print('Verified and extracted',name,flush=True)
