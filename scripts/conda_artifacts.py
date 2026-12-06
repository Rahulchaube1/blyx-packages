"""Build deterministic Conda archives and repository metadata."""
import bz2
import hashlib
import io
import json
import tarfile


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def conda_archive(payload, index, about, licenses, executables=()):
    paths = [{"_path": path, "path_type": "hardlink", "sha256": digest(data), "size_in_bytes": len(data)}
             for path, data in sorted(payload.items())]
    files = {**payload, **licenses,
             "info/index.json": encoded(index), "info/about.json": encoded(about),
             "info/paths.json": encoded({"paths_version": 1, "paths": paths}),
             "info/files": ("\n".join(sorted(payload)) + "\n").encode()}
    if index.get("noarch"):
        files["info/link.json"] = encoded({"package_metadata_version": 1, "noarch": {"type": "generic"}})
    result = io.BytesIO()
    with tarfile.open(fileobj=result, mode="w:bz2", format=tarfile.PAX_FORMAT) as archive:
        for name, data in sorted(files.items()):
            member = tarfile.TarInfo(name)
            member.size = len(data)
            member.mode = 0o755 if name in executables else 0o644
            archive.addfile(member, io.BytesIO(data))
    return result.getvalue()


def keep_artifact(path, data):
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"{path.name} already exists with different contents. Increase its build number or release version.")
        return
    path.write_bytes(data)


def write_repo_index(folder, records):
    raw = encoded({"info": {"subdir": folder.name}, "packages": records, "packages.conda": {},
                   "removed": [], "repodata_version": 1})
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "repodata.json").write_bytes(raw)
    (folder / "repodata.json.bz2").write_bytes(bz2.compress(raw))
