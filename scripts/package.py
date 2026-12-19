"""Build the Splunkbase tarball from an explicit file list and verify it."""

import configparser
import gzip
import hashlib
import io
from pathlib import Path
import re
import tarfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "TA-kerio"
APP_FILES = (
    "default/app.conf", "default/props.conf", "metadata/default.meta",
    "static/appIcon.png", "static/appIcon_2x.png",
)
DOCUMENTS = ("LICENSE", "README.md")


def regular(path):
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError(f"Unexpected link: {path}")
    if not path.is_file():
        raise ValueError(f"Expected regular file: {path}")
    data = path.read_bytes()
    if not data:
        raise ValueError(f"Empty file: {path}")
    if path.suffix != ".png":
        text = data.decode("utf-8")
        if "\r" in text or not text.endswith("\n") or text.startswith("\ufeff"):
            raise ValueError(f"Expected UTF-8 without BOM and LF endings: {path}")
    return data


def collect():
    dirs = {APP} | {(APP / entry).parent for entry in APP_FILES}
    for path in dirs:
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)() or not path.is_dir():
            raise ValueError(f"Invalid app directory: {path}")
    expected = {APP / entry for entry in APP_FILES} | (dirs - {APP})
    if set(APP.rglob("*")) != expected:
        raise ValueError("Unexpected or missing app files. Build from a clean checkout.")
    files = {name: regular(APP / name) for name in APP_FILES}
    files.update({name: regular(ROOT / name) for name in DOCUMENTS})
    conf = configparser.ConfigParser(interpolation=None)
    conf.read_string(files["default/app.conf"].decode("utf-8"))
    version = conf["launcher"]["version"]
    if conf["package"]["id"] != APP.name or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Check app ID and release version")
    entries = {path.relative_to(ROOT).as_posix(): None for path in dirs}
    entries.update({f"{APP.name}/{key}": data for key, data in files.items()})
    return version, dict(sorted(entries.items()))


def build():
    version, entries = collect()
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=buf, mode="wb", mtime=0, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for name, data in entries.items():
                info = tarfile.TarInfo(name)
                if data is None:
                    info.type = tarfile.DIRTYPE
                    info.mode = 0o755
                    tar.addfile(info)
                else:
                    info.mode = 0o644
                    info.size = len(data)
                    tar.addfile(info, io.BytesIO(data))
    buf.seek(0)
    with tarfile.open(fileobj=buf, mode="r:gz") as tar:
        if tar.getnames() != list(entries):
            raise ValueError("Unexpected paths or duplicate members")
        for entry in tar:
            data = entries[entry.name]
            if data is None:
                if not entry.isdir():
                    raise ValueError(f"Expected directory: {entry.name}")
            elif not entry.isfile() or tar.extractfile(entry).read() != data:
                raise ValueError(f"Content mismatch: {entry.name}")
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    archive = out / f"{APP.name}-{version}.tar.gz"
    archive.write_bytes(buf.getvalue())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    line = f"{digest}  {archive.name}\n"
    out.joinpath(archive.name + ".sha256").write_bytes(line.encode("ascii"))
    print(line, end="")


if __name__ == "__main__":
    build()
