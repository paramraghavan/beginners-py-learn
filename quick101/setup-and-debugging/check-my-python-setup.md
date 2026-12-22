# Check my python setup

- python -m site
- python -m site --user-site
- pip config list
- python -m pip config list
- python -m pip config list -v
- python -m pip config set key value # updates pip.conf(or pip.ini on Windows), here you set the custom package index URL for pip
  - for example pip config set global.index-url https://my.private.pypi.org/simple/
- python -m pip list -v 
- pip -V
- pip show <package>
- Check python being used by the current python console/env
- python -v --> track import sequences in Python code

```python
import sys

print(sys.executable)
```

- [env.md](../env.md)
- [pipenv.md](../pipenv.md)

## To list all Python installations on your PC, you can try the following methods:

- Using the command prompt or terminal:

  **On Windows:**
   ```
   where python
   ```

  **On macOS or Linux:**
   ```
   which -a python
   which -a python3
   ```
  These commands will show the paths of Python executables in your system PATH.

2. Check common installation directories:
   On Windows, look in:
    - C:\Python*
    - C:\Program Files\Python*
    - C:\Users\YourUsername\AppData\Local\Programs\Python

   On macOS or Linux, check:
    - /usr/bin/python*
    - /usr/local/bin/python*
    - /opt/homebrew/bin/python* (for Homebrew installations on macOS)

- Use the `py` launcher (Windows only):
   ```
   py -0
   ```
  This will list all Python versions registered with the py launcher.

- Check your system's package manager:

  On macOS with Homebrew:
   ```
   brew list | grep python
   ```

  On Linux (Ubuntu/Debian):
   ```
   dpkg --list | grep python
   ```

- Use a PowerShell script (Windows):

   ```powershell
   Get-ChildItem -Path C:\ -Include python.exe -File -Recurse -ErrorAction SilentlyContinue
   ```

  This will search for all `python.exe` files on your C drive.

## List/Print the dependencies for installed packages

```shell
# Method 1: Using pip show
pip show package_name
pip show package_name | grep Requires:      # direct dependencies
pip show package_name | grep Required-by:   # packages that depend on this one
# Example:
pip show requests   # Shows metadata including dependencies

# Method 2: Using pipdeptree
pip install pipdeptree
pipdeptree -p package_name  # Shows dependency tree for specific package
```

## List/Print the dependencies for not yet installed packages

```shell
# Method 1: Ask pip what it would install, without installing it (pip 22.2 or later)
python -m pip install --dry-run package_name

# Method 2: Using yolk3k
pip install yolk3k
yolk -D package_name

# Method 3: Check PyPI website
# Visit https://pypi.org/project/package_name/

# Method 4: Using pip-tools
pip install pip-tools
pip-compile --no-annotate --no-emit-index-url <(echo "package_name")
```

> For installed packages: **pip show package_name**

> For packages that aren't installed yet:
> check the PyPI website or use **pip install --dry-run package_name**.
> `pip show` works only for installed packages. It can't read a `.whl` file.

## Custom script

- Checks if the package is installed before attempting analysis
- Option to automatically install missing packages
- Recursively install dependencies if needed
- Direct dependencies (immediately required by the package)
- All dependencies (including transitive/nested dependencies)

```shell
# run these from the quick101 folder

# analyze only
python package_dependency_analyzer.py requests

# analyze and auto install as needed
python package_dependency_analyzer.py requests --install
```

The script: [package_dependency_analyzer.py](../package_dependency_analyzer.py)

The script needs `pkg_resources`, which recent Python versions don't include. If you get
`No module named 'pkg_resources'`, use `pipdeptree` (Method 2 above) instead.

# Errors and how to handle

## A library is missing: `ModuleNotFoundError`

```text
ModuleNotFoundError: No module named 'requests'
```

**What it means:** the Python running your program can't find `requests`. Usually it isn't installed, or it's installed
in a different Python.

**Fix it in three steps.** If your project has a `.venv`, activate it first (see [virtaul-env.md](virtaul-env.md)).

1. Check which Python you're using:

   ```bash
   python -c "import sys; print(sys.executable)"
   ```

2. Check whether that Python has the library:

   ```bash
   python -m pip show requests
   ```

3. If it isn't found, install it:

   ```bash
   python -m pip install requests
   ```

Use `python -m pip`, not just `pip`. The library then goes into the same Python that you checked.
On a Mac or Linux without a `.venv`, the command may be `python3` instead of `python`.

**Still failing?**

| Check | What to do |
|---|---|
| Your editor or notebook uses another Python | Select the Python in `.venv`. In a notebook, install with `%pip install requests`. |
| The install name and import name differ | Install `pyyaml`, but write `import yaml`. See the table below. |
| Your own file has the library's name | Rename it. A file called `requests.py` hides the real library. The error is often different, such as `module 'requests' has no attribute 'get'`. |
| pip says `externally-managed-environment` | Create a `.venv` and install there. See [break_system_packages.md](break_system_packages.md). |
| pip can't find or download the library | See [pip-install-errors.md](pip-install-errors.md). |

**Common libraries with two names:**

| You install | You import |
|---|---|
| `pyyaml` | `yaml` |
| `scikit-learn` | `sklearn` |
| `beautifulsoup4` | `bs4` |
| `pillow` | `PIL` |
| `python-dotenv` | `dotenv` |
| `opencv-python` | `cv2` |

**Watch out:** don't install a library just because its name matches the import. Check the name in the library's own
documentation first, because a different package may have that name.

## Your own folder isn't found

```text
project/
├── folder1/
│   └── file11.py      <- contains: from folder2 import file21
└── folder2/
    └── file21.py
```

Running `python folder1/file11.py` gives:

```text
ModuleNotFoundError: No module named 'folder2'
```

**Why:** when you run a file directly, Python looks for imports in **that file's folder** (`folder1`), not in the folder
you're standing in. It never looks in `project`, so it can't see `folder2`.

**Best fix:** go to the parent folder and run the file as a module. Use dots and leave out `.py`:

```bash
cd project
python -m folder1.file11
```

With `-m`, Python also looks in the current folder, so it finds `folder2`.

**Other ways:**

- **For a project you'll keep:** make it installable, then run `python -m pip install -e .` once.
  See [python_module_path_setup.md](python_module_path_setup.md).
- **Set `PYTHONPATH`** to the parent folder. It lasts only for the current terminal window:

  ```bash
  # macOS or Linux
  export PYTHONPATH="/path/to/project:$PYTHONPATH"
  ```

  ```bat
  :: Windows Command Prompt
  set PYTHONPATH=C:\path\to\project;%PYTHONPATH%
  ```

- **Quick workaround:** add the parent folder at the top of `file11.py`, before the import. It works, but every file
  needs it:

  ```python
  import sys
  from pathlib import Path

  sys.path.append(str(Path(__file__).resolve().parent.parent))
  from folder2 import file21
  ```

**Watch out:**

- **Adding `__init__.py` doesn't fix this error by itself.** It marks a folder as a package, but it doesn't change where
  Python looks. It's still good to add one to each folder of a real package.
- **`from ..folder2 import file21` doesn't work here.** The two dots mean "one package up", but `project` isn't a
  package. It fails with `attempted relative import with no known parent package` or
  `attempted relative import beyond top-level package`.

## Debug stacktrace 
strace -s 1024 > /tmp/why.txt -f python your_script.py
strace -s 1024 -f python test_jwt.py > /tmp/why.txt 2>&1
strace -s 1024 -f -o /tmp/why.txt python test_jwt.py

Above command traces system calls made by your Python script with these key elements:

- `-s 1024`: Sets maximum string size to 1024 bytes (default is 32)
- `> /tmp/why.txt`: Redirects trace output to this file
- `-f`: Follows child processes (traces subprocess forks)
- Traces all system calls made by `python your_script.py`
  The trace output will show every system call, its arguments, and return values, useful for debugging or understanding
  program behavior at the OS level.

## see also
[debugging-with-python.md](debugging-with-python.md)