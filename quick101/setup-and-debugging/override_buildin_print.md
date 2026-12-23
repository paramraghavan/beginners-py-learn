# Function to override `print()`

This function both prints to console and logs to a file:

```python
import logging
import builtins

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('output.log'),
        logging.StreamHandler()  # This also prints to console
    ]
)

# Save reference to original print
_original_print = builtins.print


def custom_print(*args, sep=' ', end='\n', file=None, flush=False):
    """
    Custom print function that prints to console and logs to file
    """
    # Convert args to string like print does
    message = sep.join(str(arg) for arg in args)

    # Log to file
    logging.info(message)

    # Also use original print (optional, since StreamHandler already prints)
    # _original_print(*args, sep=sep, end=end, file=file, flush=flush)


# Override built-in print
builtins.print = custom_print

# Test it
print("This will be printed and logged!")
print("Multiple", "arguments", "work", "too")
print("Numbers:", 42, 3.14)
```

**Alternative approach** (if you don't want to override the built-in):

```python
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    filename='output.log',
    filemode='a'
)


def print_and_log(*args, sep=' ', end='\n', **kwargs):
    """
    Print to console and log to file
    """
    message = sep.join(str(arg) for arg in args)

    # Print to console
    print(*args, sep=sep, end=end, **kwargs)

    # Log to file
    logging.info(message)


# Usage
print_and_log("This appears in console and log file")
```

**Key features:**

- Maintains `print()` signature (supports `sep`, `end`, etc.)
- Logs with timestamp automatically
- Can easily restore original `print()` if needed: `builtins.print = _original_print`

# How to make it work with all my libraries/modules
Override `print` once, at the top of the file you start. It then works for all modules, also for those that are
already imported, because Python looks up `print` each time it is called. Do it first, so that you also catch what
modules print **while** they are imported:

```python
import builtins
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    filename='output.log'
)

_original_print = builtins.print


def custom_print(*args, sep=' ', end='\n', file=None, flush=False):
    message = sep.join(str(arg) for arg in args)
    logging.info(message)
    _original_print(*args, sep=sep, end=end, file=file, flush=flush)


# Override first, to also catch prints during the imports
builtins.print = custom_print

# Now import modules - they will use custom_print
import requests
import pandas as pd
from my_module import some_function

# All print() calls in those modules will now use custom_print
```

**Important timing consideration:**

```python
import my_module  # prints while it is imported: NOT caught
import builtins

builtins.print = custom_print

my_module.some_function()  # prints now: caught
```

**Best practice - put override in a separate file:**

```python
# override_print.py
import builtins
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    filename='output.log'
)

_original_print = builtins.print


def custom_print(*args, sep=' ', end='\n', file=None, flush=False):
    message = sep.join(str(arg) for arg in args)
    logging.info(message)
    _original_print(*args, sep=sep, end=end, file=file, flush=flush)


builtins.print = custom_print
```

Then in your main script:

```python
# main.py
import override_print  # Do this FIRST

import pandas as pd
import requests

# ... other imports

# Now all modules use the custom print
print("This is logged!")
```
This way, the override happens before any other import, so all `print()` calls in this program use your custom version.
The exception is a module that saved the original function for itself, for example with `my_print = print`.