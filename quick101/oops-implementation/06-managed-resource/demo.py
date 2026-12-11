import gzip
from pathlib import Path
from tempfile import TemporaryDirectory

from api import open_reader


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        plain = Path(directory) / "example.txt"
        compressed = Path(directory) / "example.txt.gz"
        plain.write_text("one\n\nthree\n", encoding="utf-8")
        with gzip.open(compressed, "wt", encoding="utf-8") as stream:
            stream.write(plain.read_text(encoding="utf-8"))

        for path, is_compressed in ((plain, False), (compressed, True)):
            with open_reader(path, compressed=is_compressed) as reader:
                print(f"{path.name}:", [reader.read_line() for _ in range(4)])
