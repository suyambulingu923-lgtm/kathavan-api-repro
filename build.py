"""Build a stable Kathavan release using only the standard library."""
import datetime as dt
import getpass
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2) + "\n").encode()


def main():
    version = (ROOT / "VERSION").read_text().strip()
    heading = f"## {version} - "
    date = next(line[len(heading):] for line in
                (ROOT / "CHANGELOG.md").read_text(encoding="utf8").splitlines()
                if line.startswith(heading))
    midnight = dt.datetime.fromisoformat(date).replace(tzinfo=dt.timezone.utc)
    epoch = int(os.getenv("SOURCE_DATE_EPOCH", int(midnight.timestamp())))
    files = {"VERSION": (version + "\n").encode(),
             "BUILD-INFO.json": encode(dict(name="kathavan-api", version=version,
                                            source_date=date))}
    src = ROOT / "src"
    for path in (src / "kathavan_api").rglob("*"):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            continue
        name = path.relative_to(src).as_posix()
        data = path.read_bytes()
        if path.suffix in {".py", ".json", ".html", ".css", ".js"}:
            data = data.replace(b"\r\n", b"\n")
        if path.suffix in {".html", ".css", ".js"}:
            data = b"".join(line.rstrip() + b"\n" for line in data.splitlines())
        if path.suffix == ".py":
            compile(data, name, "exec")
        files[name] = data
    files["MANIFEST.json"] = encode({"files": {k: digest(v) for k, v in files.items()}})
    prefix = f"kathavan-api-{version}"
    out = ROOT / "dist" / (prefix + ".tar.gz")
    out.parent.mkdir(exist_ok=True)
    with out.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                                             mtime=epoch, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for name, data in sorted(files.items()):
                info = tarfile.TarInfo(prefix + "/" + name)
                info.size, info.mtime, info.mode = len(data), epoch, 0o644
                tar.addfile(info, io.BytesIO(data))
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                         stderr=subprocess.DEVNULL, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        commit = None
    sha = digest(out.read_bytes())
    record = dict(builder=getpass.getuser() + "@" + platform.node(), python=sys.version,
                  built_at=dt.datetime.now(dt.timezone.utc).isoformat(), commit=commit, sha256=sha)
    out.with_name("build-record.json").write_bytes(encode(record))
    print("built", out.name)
    print("sha256", sha)


if __name__ == "__main__":
    main()
