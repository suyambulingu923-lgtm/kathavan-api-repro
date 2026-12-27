# Task 2: Reproducible Release Build

## Explanation

Upload 2 was live on prod-api-01 for release 2.14.0.
All 31 of its files had the same SHA-256 values as their production copies.
Only three files from Upload 1 matched, and 28 had different contents.
The tool reported NO MATCH for Upload 2 because the server also had a file called .deployed that was absent from both archives.
The original 2.15.0 script included the current time and a random ID, so even two builds on the same machine gave different hashes.
The fixed script uses the release date from CHANGELOG.md, sorts the files, and keeps the actual build time in a separate record.
Identical builds let another developer rebuild the same source and compare the result with a trusted release hash to detect unexpected changes.

## Evidence

The [full comparison](results/diff.txt) lists file differences. Upload 1 alone included config/local-overrides.json with debug enabled and a compiled test file.
See [Upload 1](results/upload-1.txt) and [Upload 2](results/upload-2.txt).

| BUILD-INFO.json | SHA-256 |
| --- | --- |
| Production and Upload 2 | 06c0233484db09a96a31999e8597e46c67a5065b43f7c5a85ee6d931e2373aae |
| Upload 1 | 580a6af5cf0f0374da6f5aca26c476f73dadaa12d5641912833f285d45c97ffe |

## Commands and results

Run from the repo folder with the original kit's evidence folder alongside it. Use a fresh starter copy for the first two builds.

```powershell
$a = "../evidence/upload-1/kathavan-api-2.14.0.tar.gz"
$b = "../evidence/upload-2/kathavan-api-2.14.0.tar.gz"
$p = "../evidence/prod-api-01_release-2.14.0.sha256"
python tools/inspect_artifact.py --diff $a $b
python tools/inspect_artifact.py $a --against $p
python tools/inspect_artifact.py $b --against $p
python build.py
python build.py
```

Original hashes from two successive builds

```
sha256 08987566b9cf4d3d6014809283b9ef6c0894af10b5b240313ee2ad12be54c984
sha256 2d6d898127473af10c7c39d40710ff28e39760650426fbef05dad87f2a3f4088
```

Run in this corrected repository. See [build changes](results/build.patch).

```powershell
python build.py
python build.py
python tools/verify_repro.py
python -m unittest discover -s tests
```

Both corrected builds and both [isolated builds](results/check.txt) produced the same SHA-256 on Linux. All eight application tests passed.

```
e580a9f1601ef89ba5330c675f280c225efe3bce9eb635da32e2fa042f9a5658
```
