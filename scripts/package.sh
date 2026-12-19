#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
py="${PYTHON:-python3}"
"$py" -B -m unittest discover -s tests -v
"$py" - <<'PY'
import gzip
import hashlib
import io
import tarfile
from pathlib import Path

app = Path("TA-kerio")
version = "1.0.0"
paths = [app, app / "default", app / "default/app.conf", app / "default/props.conf",
         app / "metadata", app / "metadata/default.meta"]
directories = {app, app / "default", app / "metadata"}
if set(app.rglob("*")) != set(paths[1:]):
    raise SystemExit("Unexpected or missing app files. Build from a clean checkout.")
files = {}
for path in paths:
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise SystemExit(f"Refusing link: {path}")
    if path in directories:
        if not path.is_dir():
            raise SystemExit(f"Expected directory: {path}")
        continue
    if not path.is_file():
        raise SystemExit(f"Expected regular file: {path}")
    data = path.read_bytes()
    if b"\r" in data or not data.endswith(b"\n") or data.decode("utf-8").startswith("\ufeff"):
        raise SystemExit(f"Expected UTF-8 without BOM, LF and final newline: {path}")
    files[path.as_posix()] = data
if f"version = {version}".encode() not in files["TA-kerio/default/app.conf"].splitlines():
    raise SystemExit("Check the version in app.conf before packaging.")

buffer = io.BytesIO()
with gzip.GzipFile(filename="", fileobj=buffer, mode="wb", mtime=0, compresslevel=9) as gz:
    with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path in paths:
            info = tarfile.TarInfo(path.as_posix())
            if path in directories:
                info.type = tarfile.DIRTYPE
                info.mode = 0o755
                tar.addfile(info)
            else:
                data = files[info.name]
                info.mode = 0o644
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))

buffer.seek(0)
with tarfile.open(fileobj=buffer, mode="r:gz") as tar:
    if tar.getnames() != [p.as_posix() for p in paths]:
        raise SystemExit("Incorrect archive layout")
    for entry in tar:
        if entry.name in files:
            if not entry.isfile() or tar.extractfile(entry).read() != files[entry.name]:
                raise SystemExit(f"Content mismatch: {entry.name}")
        elif not entry.isdir():
            raise SystemExit(f"Expected directory: {entry.name}")
        print(entry.name)

out = Path("dist")
out.mkdir(exist_ok=True)
archive = out / f"{app.name}-{version}.tar.gz"
archive.write_bytes(buffer.getvalue())
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
line = f"{digest}  {archive.name}\n"
out.joinpath(archive.name + ".sha256").write_bytes(line.encode("ascii"))
print(line, end="")
PY
