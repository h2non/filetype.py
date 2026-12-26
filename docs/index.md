# filetype.py

Small, dependency-free Python package to infer file type and MIME type by checking the magic numbers signature of a file or buffer.

## Installation

```bash
pip install filetype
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
