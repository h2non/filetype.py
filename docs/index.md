# filetype2

Small, dependency-free Python package to infer file type and MIME type by checking the magic numbers signature of a file or buffer.

`filetype2` is a maintained fork of [`h2non/filetype.py`](https://github.com/h2non/filetype.py) providing modern packaging, PEP 561 type stubs, updated Python 3.11–3.15 support, and active maintenance while keeping full drop-in `import filetype` compatibility.

## Installation

```bash
pip install filetype2
```

If migrating from `filetype`:

```bash
pip uninstall filetype && pip install filetype2
```

## Quick Start

```python
import filetype

kind = filetype.guess("sample.jpg")
if kind is None:
    print("Cannot guess file type!")
else:
    print(f"File extension: {kind.extension}")
    print(f"File MIME type: {kind.mime}")
```

## Contents

```{toctree}
:maxdepth: 2

examples
api
contributing
contributors
changelog
```
