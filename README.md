# Blyx source packages

Install individual Blyx frameworks and libraries with Conda, or download them together as a ZIP. The 2026.12.05 collection contains **215 frameworks and 209 libraries**. Every project includes a runnable Blyx example with expected output, its licenses and an exact source revision. Framework packages include an installation check and two more examples. Run `batch_example.blyx` for the batch interface and `window_example.blyx` for the new replay, named-column or tensor-budget operations. Both files live in the package’s vendor directory. The 214 updated frameworks validate saved checkpoints, accept a UTF-8 byte order mark in TSV headers, or calculate the largest logical input/output buffer total across a batch of tensor shapes. [Framework directory](https://www.blyx-lang.space/frameworks) · [Library directory](https://www.blyx-lang.space/libraries) · [Release downloads](https://github.com/Rahulchaube1/blyx-packages/releases)

<!-- blyx-repository-traffic -->
[![GitHub views, clones, stars and forks for blyx-packages](https://raw.githubusercontent.com/Rahulchaube1/blyxxxx/refs/heads/codex/github-traffic/cards/blyx-packages.svg)](https://github.com/Rahulchaube1/blyxxxx/blob/codex/github-traffic/README.md#blyx-packages)

## Install the compiler

Use the same Conda environment for the Blyx project CLI and a package. The native compiler is available for Windows x64, Intel and Apple Silicon macOS, and Linux x64 or ARM64 with glibc 2.39 or newer.

```sh
conda create -y -n blyx-dev --override-channels -c https://rahulchaube1.github.io/blyx-packages blyxc=0.6.0 blyx-moments=0.1.0
conda activate blyx-dev
blyx --version
blyx new example
```

Both `blyx` and `blyxc` are on the activated environment’s PATH. The package retains the upstream native library, C header, Python bridge and toolchain manager. Windows and Linux x64 also include the self-hosted compiler and its Blyx source. The Linux archives target glibc 2.39. The macOS minimum targets encoded in the binaries are 10.12 on Intel and 11.0 on ARM64. [Native package checksums](https://rahulchaube1.github.io/blyx-packages/compiler-SHA256SUMS) · [Signed upstream release](https://github.com/Rahulchaube1/blyxxxx/releases/tag/v0.6.0)

## Install individual packages

The project maintains a public Conda channel at `https://rahulchaube1.github.io/blyx-packages`. Its `noarch` packages contain portable source. A package retains its upstream release version. The examples and framework checks in this collection run with the `native-run` command in the Blyx 0.2.3 toolchain, which requires Rust and a host linker. [Blyx toolchain downloads](https://github.com/Rahulchaube1/blyxxxx/releases/tag/v0.2.3)

```sh
conda create -y -n blyx-demo --override-channels -c https://rahulchaube1.github.io/blyx-packages blyxtorch=0.7.0 blyx-moments=0.1.0
conda activate blyx-demo
```

On macOS or Linux, run the Moments example with the following command.

```sh
blyxc native-run "$CONDA_PREFIX/share/blyx/moments/main.blyx"
```

On Windows, run this in PowerShell after activating the environment.

```powershell
blyxc native-run (Join-Path $env:CONDA_PREFIX 'share/blyx/moments/main.blyx')
```

The example prints `3`, `12` and `2` on separate lines. Use `share/blyx/blyxtorch/main.blyx` to run the differentiation example. To check the installed BlyxTorch functions, run `blyxc native-run "$CONDA_PREFIX/share/blyx/blyxtorch/vendor/blyxtorch/verify_install.blyx"` on macOS or Linux. A successful run prints `blyxtorch: installation checks passed`. To find other package names and versions, search the channel.

```sh
conda search --override-channels -c https://rahulchaube1.github.io/blyx-packages "*"
```

## Install the collection

The [release ZIP and SHA-256 checksums](https://github.com/Rahulchaube1/blyx-packages/releases/tag/v2026.12.05) are available without an account. Extract the ZIP and run `blyxc native-run share/blyx/moments/main.blyx` from its root. Each directory under `share/blyx` contains a complete example project. To use Moments in your own program, copy the project's `vendor/moments` directory into your own `vendor` directory and import `use vendor::moments::moments;`. Copying the entire module directory preserves its local dependencies.

The full collection is also distributed through the project's [Homebrew tap](https://github.com/Rahulchaube1/homebrew-blyx) and [Scoop bucket](https://github.com/Rahulchaube1/scoop-blyx).

```sh
brew install rahulchaube1/blyx/blyx-packages
blyxc native-run "$(brew --prefix rahulchaube1/blyx/blyx-packages)/share/blyx/moments/main.blyx"
```

```powershell
scoop bucket add blyx https://github.com/Rahulchaube1/scoop-blyx
scoop install blyx/blyx-packages
blyxc native-run (Join-Path (scoop prefix blyx-packages) 'share/blyx/moments/main.blyx')
```

## Run a framework’s batch example

After installing a framework, run its `vendor/<slug>/batch_example.blyx` from the installed project directory. Compare stdout with `batch_example.expected.txt` in the same folder. In the BlyxTorch project, use `blyxc native-run vendor/blyxtorch/batch_example.blyx`. [BlyxTorch examples on Nest](https://nest.blyx-lang.space/packages/blyxtorch.html#batch)

## Reproduce and verify a release

`snapshot.json` pins the original library catalog and the Blyx Nest revision used for all frameworks and the additional libraries. `nest-packages.json` records each Nest package’s source commit, license and Nest archive checksum. The Conda catalog records the package name, version, entry module and checksum of the finished Conda package. Older versions remain available in the channel index. [Machine-readable catalog](https://rahulchaube1.github.io/blyx-packages/catalog.json) · [Conda package index](https://rahulchaube1.github.io/blyx-packages/noarch/repodata.json)

With Python 3.10 or later, run `python scripts/build_channel.py` to reproduce the Conda channel under `docs` and the collection ZIP under `dist`. The build refuses to replace a published package with different bytes at the same version and build number. To test installed projects, run `python scripts/test_installs.py PREFIX`, where `PREFIX` contains the installed `share/blyx` directory and `blyxc` is on PATH. To check one package, append `--package moments`.

The public checksum file covers the collection ZIP and all 424 current Conda archives. CI compares the independently built checksums against this file. The release ZIP uses classic zlib. Python builds linked to zlib-ng can produce different compressed ZIP bytes from the same source files. [SHA-256 checksums](https://rahulchaube1.github.io/blyx-packages/SHA256SUMS)

## Maintainer and support

Blyx is an open-source project created by Rahul Chaube. [GitHub](https://github.com/Rahulchaube1) · [LinkedIn](https://www.linkedin.com/in/rahulchaube1) · [Community](https://www.blyx-lang.space/community) · [GitHub Sponsors](https://github.com/sponsors/Rahulchaube1) · [Buy Me a Coffee](https://buymeacoffee.com/rahulchaube)
