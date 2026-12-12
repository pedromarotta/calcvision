"""Download exact vendor classic SDK locally, not into global Arduino packages.
Run only if esp32 core 4.0.0's esp32-libs dependency is missing. No credentials.
"""
from pathlib import Path
import hashlib
import urllib.request
import zipfile
BASE=Path(__file__).resolve().parent/"artifacts"
URL="https://github.com/espressif/arduino-esp32/releases/download/4.0.0/esp32-libs-4.0.0.zip"
SHA256="2dd193923a6483a00116edfc7026a0789225e345785d4bd7a9871c5e14f8d927"

def main():
    BASE.mkdir(exist_ok=True)
    archive=BASE/"esp32-libs-4.0.0.zip"
    if not archive.exists():
        with urllib.request.urlopen(URL,timeout=60) as response, archive.open("wb") as output:
            while chunk:=response.read(1024*1024):
                output.write(chunk)
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=SHA256:
        raise SystemExit("SDK checksum mismatch; refusing extraction")
    dest=BASE/"sdk"
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            p=(dest/item.filename).resolve()
            if not p.is_relative_to(dest.resolve()):
                raise SystemExit("Invalid archive path")
        z.extractall(dest)
    print("Verified isolated classic ESP32 SDK 4.0.0:",dest/"esp32-libs")

if __name__=="__main__":
    main()
