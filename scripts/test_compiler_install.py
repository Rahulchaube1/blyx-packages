"""Install the pinned compiler through Conda, then exercise it and a vendored library."""
import argparse
import sys
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = "https://rahulchaube1.github.io/blyx-packages"


def test(channel, version):
    conda = os.environ.get("CONDA_EXE", "conda")
    with tempfile.TemporaryDirectory(prefix="blyx-conda-") as stage:
        prefix = Path(stage) / "env"
        env = {**os.environ, "CONDA_PKGS_DIRS": str(Path(stage) / "cache")}
        subprocess.run([conda, "create", "-y", "-p", str(prefix), "--override-channels", "-c", channel,
                        f"blyxc={version}=0", "blyx-moments=0.1.0"], env=env, check=True)
        def run(*args):
            p = subprocess.run([conda, "run", "--no-capture-output", "-p", str(prefix), *args],
                               env=env, check=True, capture_output=True, text=True)
            return p.stdout.strip().splitlines()
        assert run("blyxc", "--version") == ["blyxc " + version]
        assert run("blyx", "--version") == ["blyx " + version]
        assert run("blyxup", "--version")[0].startswith("blyxup ")
        source = prefix / "share/blyx/moments/main.blyx"
        assert run("blyx", "run", str(source)) == ["3", "12", "2"]
        root = prefix / "Library" if os.name == "nt" else prefix
        assert (root / "include/blyx.h").is_file() and (root / "share/blyx/blyx.py").is_file()
        libs = list((root / ("bin" if os.name == "nt" else "lib")).glob("*blyxc.*"))
        shared = next(p for p in libs if p.suffix.lower() in {".dll", ".so", ".dylib"})
        # The child releases its DLL handle before TemporaryDirectory removes the environment.
        subprocess.run([sys.executable, "-c",
                        "import ctypes, sys; assert ctypes.CDLL(sys.argv[1]).blyx_abi_version() == 1",
                        str(shared)], check=True)
        print(f"Installed Blyx {version}, exercised both aliases, Nest source example (3, 12, 2) and embedding ABI 1.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", default=(ROOT / "docs").resolve().as_uri())
    parser.add_argument("--version", default="0.6.0")
    args = parser.parse_args()
    test(PUBLIC if args.channel == "published" else args.channel, args.version)
