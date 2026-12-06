"""Repackage the exact, checksum-pinned compiler release into the native Conda subdirectories."""
import argparse
import hashlib
import io
import json
import tarfile
import urllib.request
import zipfile
from pathlib import Path

from conda_artifacts import conda_archive, digest, encoded, keep_artifact, write_repo_index

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/Rahulchaube1/blyxxxx"
ABOUT = {
    "home": "https://www.blyx-lang.space",
    "dev_url": REPO,
    "doc_url": "https://doc.blyx-lang.space",
    "license": "MIT OR Apache-2.0",
    "summary": "Blyx project CLI, compiler, toolchain manager and C embedding interface.",
}


def download(version, target, cache):
    name = target["archive"]
    path = cache / name
    if path.is_file():
        data = path.read_bytes()
    else:
        request = urllib.request.Request(f"{REPO}/releases/download/v{version}/{name}",
                                         headers={"User-Agent": "Blyx-Conda-release"})
        with urllib.request.urlopen(request, timeout=90) as response:
            data = response.read()
    if digest(data) != target["sha256"]:
        raise ValueError(f"Incorrect release checksum for {name}")
    if not path.exists():
        path.write_bytes(data)
    return data


def installed_paths(subdir):
    win = subdir == "win-64"
    prefix, suffix = ("Library/", ".exe") if win else ("", "")
    tools = ["blyx", "blyxc", "blyxup"]
    if subdir in ("win-64", "linux-64"):
        tools.append("blyxc-selfhost")
    paths = {tool + suffix: prefix + "bin/" + tool + suffix for tool in tools}
    if "blyxc-selfhost" in tools:
        paths["share/blyx/compiler.blyx"] = prefix + "share/blyx/compiler.blyx"
    shared = "blyxc.dll" if win else "libblyxc.dylib" if subdir.startswith("osx") else "libblyxc.so"
    paths[shared] = prefix + ("bin/" if win else "lib/") + shared
    paths["include/blyx.h"] = prefix + "include/blyx.h"
    paths["blyx.py"] = prefix + "share/blyx/blyx.py"
    return paths


def payload(data, subdir):
    mapping = installed_paths(subdir)
    if subdir == "win-64":
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = {e.filename: archive.read(e) for e in archive.infolist() if not e.is_dir()}
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
            members = {e.name: archive.extractfile(e).read() for e in archive if e.isfile()}
    if set(members) != set(mapping):
        raise ValueError(f"Unexpected compiler release members on {subdir}: {set(members) ^ set(mapping)}")
    return {dst: members[src] for src, dst in mapping.items()}


def build_compilers(channel, cache):
    cache.mkdir(parents=True, exist_ok=True)
    releases = json.loads((ROOT / "compiler-releases.json").read_bytes())
    licenses = {"info/licenses/" + name: (ROOT / name).read_bytes() for name in ("LICENSE-MIT", "LICENSE-APACHE")}
    sums, descriptions, by_subdir = [], {}, {}
    for release in sorted(releases, key=lambda row: tuple(map(int, row["version"].split(".")))):
        version, build = release["version"], release["build_number"]
        for subdir, target in sorted(release["platforms"].items()):
            data = payload(download(version, target, cache), subdir)
            os_name, arch = subdir.split("-", 1)
            index = {"name": "blyxc", "version": version, "build": str(build), "build_number": build,
                     "timestamp": release["timestamp"], "platform": os_name, "subdir": subdir,
                     "arch": "x86_64" if arch == "64" else arch, "depends": target["depends"],
                     "license": ABOUT["license"]}
            executables = {path for path in data if path.startswith(("bin/", "Library/bin/", "lib/"))}
            blob = conda_archive(data, index, ABOUT, licenses, executables)
            filename = f"blyxc-{version}-{build}.tar.bz2"
            folder = channel / subdir
            folder.mkdir(parents=True, exist_ok=True)
            keep_artifact(folder / filename, blob)
            sha = digest(blob)
            sums.append(f"{sha}  {subdir}/{filename}")
            by_subdir.setdefault(subdir, {})[filename] = {**index, "size": len(blob), "sha256": sha,
                "md5": hashlib.md5(blob, usedforsecurity=False).hexdigest()}
        descriptions["blyxc"] = {**ABOUT, "name":"blyxc", "version": version, "subdirs": sorted(release["platforms"])}
    for subdir, records in by_subdir.items():
        path = channel / subdir / "repodata.json"
        existing = json.loads(path.read_bytes())["packages"] if path.exists() else {}
        write_repo_index(path.parent, {**existing, **records})
    (channel / "compiler-SHA256SUMS").write_bytes(("\n".join(sorted(sums)) + "\n").encode())
    return descriptions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT / ".cache")
    parser.add_argument("--channel", type=Path, default=ROOT / "docs")
    args = parser.parse_args()
    latest = build_compilers(args.channel, args.cache)
    path = args.channel / "channeldata.json"
    metadata = json.loads(path.read_bytes())
    metadata["packages"].update(latest)
    path.write_bytes(encoded(metadata))
    print(f"Built {len(latest['blyxc']['subdirs'])} native packages for Blyx {latest['blyxc']['version']}.")
