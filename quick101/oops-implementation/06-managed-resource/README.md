# 06 · Managed resources with a context manager

Use a context manager when an API opens a resource that must be released even if work fails. The reader exposes one line-reading contract. The factory hides the mechanics of plain text and gzip files.

```bash
python3 06-managed-resource/demo.py
```

```python
from pathlib import Path

from api import open_reader

with open_reader(Path("events.txt.gz"), compressed=True) as reader:
    while (line := reader.read_line()) is not None:
        print(line)
```

The demo creates both file types in a temporary directory and reads identical content. An empty string is a blank line. `None` means end of input. Leaving the `with` block closes the reader, including when an exception occurs in the caller’s code.
