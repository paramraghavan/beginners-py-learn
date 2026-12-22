# Python Design Patterns That Actually Get Used

A practical guide to the design patterns you will meet most often in real Python code: what problem each one solves, a small runnable example, and when **not** to use it.
**Requires Python 3.10 or later.** Every example runs on its own; copy it into a file and run it.

## Before You Start: Python Changes the Patterns

Most design-pattern books were written for Java and C++. In those languages, functions can't be passed around easily, so many patterns exist only to wrap a function inside a class. Python is different:

- **Functions are objects.** You can store them in variables, dicts and lists, and pass them to other functions. That replaces most Strategy, Command and Factory classes.
- **Modules are singletons.** A module is imported once, so a module-level object is already shared everywhere.
- **Duck typing.** If an object has the method you need, you can use it. No shared base class is required.
- **The standard library already implements several patterns:** `functools` (decorators, caching, single dispatch), `contextlib` (context managers), `itertools` (iterators), `abc` (template methods), `dataclasses` (builders). See [Design Patterns Built Into Python's Standard Library](python_stdlib_patterns.md) for examples of each, with from-scratch implementations.

**Rule of thumb:** reach for the simplest thing that works (a function, a dict, a dataclass), and only add a class hierarchy when the simple version starts to hurt.

## Contents

| # | Pattern | One-line purpose |
|---|---|---|
| 1 | [Factory](#1-factory) | Create the right object from a name or config |
| 2 | [Registry / Plugin](#2-registry--plugin) | Let new classes register themselves automatically |
| 3 | [Builder](#3-builder) | Build a complex object step by step |
| 4 | [Singleton](#4-singleton) | Exactly one shared instance (and why to avoid it) |
| 5 | [Decorator](#5-decorator) | Add behavior (retry, logging, caching) without editing a function |
| 6 | [Adapter](#6-adapter) | Make an incompatible object fit the interface you expect |
| 7 | [Facade](#7-facade) | One simple entry point in front of a complicated subsystem |
| 8 | [Proxy / Lazy Loading](#8-proxy--lazy-loading) | Delay or control access to an expensive object |
| 9 | [Composite](#9-composite) | Treat a group of objects the same way as one object |
| 10 | [Strategy](#10-strategy) | Swap an algorithm at runtime |
| 11 | [Template Method](#11-template-method) | Fix the steps of an algorithm, let subclasses fill them in |
| 12 | [Observer](#12-observer) | Notify many listeners when something happens |
| 13 | [Command](#13-command) | Turn an action into an object (queue it, undo it) |
| 14 | [Iterator / Generator Pipeline](#14-iterator--generator-pipeline) | Process data lazily, one item at a time |
| 15 | [Chain of Responsibility](#15-chain-of-responsibility) | Pass a request along handlers until one deals with it |
| 16 | [State](#16-state) | Change behavior when an object's state changes |
| 17 | [Context Manager](#17-context-manager) | Guarantee cleanup with `with` |
| 18 | [Dependency Injection](#18-dependency-injection) | Pass dependencies in instead of creating them inside |
| 19 | [Single Dispatch](#19-single-dispatch) | Choose a function implementation based on argument type |
| 20 | [Null Object](#20-null-object) | Replace `if x is not None` checks with a do-nothing object |
| 21 | [Interface](#21-interface) | Agree on the methods an object must have |
| 22 | [Producer-Consumer](#22-producer-consumer) | One thread creates work, another does it |
| 23 | [Multiple Producers and Consumers](#23-multiple-producers-and-consumers) | Many threads share one queue safely |
| 24 | [Threads and Thread Pool](#24-threads-and-thread-pool) | Run many waiting tasks at the same time |
| 25 | [Object Pool](#25-object-pool) | Reuse a few expensive objects, such as connections |

**Short on time?** Start with these twelve, which come up most often: [Factory](#1-factory), [Singleton](#4-singleton), [Decorator](#5-decorator), [Adapter](#6-adapter), [Facade](#7-facade), [Proxy](#8-proxy--lazy-loading), [Observer](#12-observer), [Interface](#21-interface), [Producer-Consumer](#22-producer-consumer), [Multiple Producers and Consumers](#23-multiple-producers-and-consumers), [Thread Pool](#24-threads-and-thread-pool) and [Object Pool](#25-object-pool).

---

# Creational Patterns

Creational patterns control **how objects get created**.

## 1. Factory

**Problem:** your code needs to create one of several related objects, and which one depends on a value known only at runtime: a file extension, a config setting, a user choice. Scattering `if/elif` chains everywhere makes adding a new type painful.

**Pythonic solution:** a dictionary that maps names to classes (or functions), plus one small function that looks them up.

```python
import csv
import io
import json


class CsvReader:
    def read(self, text: str) -> list[dict]:
        return list(csv.DictReader(io.StringIO(text)))


class JsonReader:
    def read(self, text: str) -> list[dict]:
        return json.loads(text)


READERS = {
    "csv": CsvReader,
    "json": JsonReader,
}


def make_reader(file_format: str):
    try:
        return READERS[file_format]()
    except KeyError:
        raise ValueError(f"Unsupported format: {file_format!r}. Choose from {sorted(READERS)}") from None


print(make_reader("csv").read("id,name\n1,Ana\n2,Raj"))
print(make_reader("json").read('[{"id": 3, "name": "Lee"}]'))

try:
    make_reader("xml")
except ValueError as error:
    print(error)
```

Output:

```text
[{'id': '1', 'name': 'Ana'}, {'id': '2', 'name': 'Raj'}]
[{'id': 3, 'name': 'Lee'}]
Unsupported format: 'xml'. Choose from ['csv', 'json']
```

**Use it when:** the type to create is chosen from data (config files, user input, file extensions).
**Avoid it when:** there is only one type. Just call the class.
**Tip:** the error message lists the valid choices. Small touches like that save debugging time.

## 2. Registry / Plugin

**Problem:** with a plain Factory, every new class means also editing the `READERS` dictionary. In a plugin system, other people add classes, and they shouldn't have to touch your code.

**Pythonic solution:** `__init_subclass__` runs automatically whenever a subclass is defined. Use it to register the subclass.

```python
class Exporter:
    registry: dict[str, type["Exporter"]] = {}

    def __init_subclass__(cls, *, name: str, **kwargs):
        super().__init_subclass__(**kwargs)
        Exporter.registry[name] = cls

    def export(self, rows: list[dict]) -> str:
        raise NotImplementedError


class CsvExporter(Exporter, name="csv"):
    def export(self, rows):
        header = ",".join(rows[0])
        lines = [",".join(str(v) for v in row.values()) for row in rows]
        return "\n".join([header, *lines])


class MarkdownExporter(Exporter, name="markdown"):
    def export(self, rows):
        header = "| " + " | ".join(rows[0]) + " |"
        divider = "|" + "---|" * len(rows[0])
        lines = ["| " + " | ".join(str(v) for v in row.values()) + " |" for row in rows]
        return "\n".join([header, divider, *lines])


rows = [{"id": 1, "name": "Ana"}, {"id": 2, "name": "Raj"}]
print("Registered:", sorted(Exporter.registry))
print(Exporter.registry["markdown"]().export(rows))
```

Output:

```text
Registered: ['csv', 'markdown']
| id | name |
|---|---|
| 1 | Ana |
| 2 | Raj |
```

Adding a new exporter is now just writing a new class. Nothing else changes. This follows the **open/closed principle**: open for extension, closed for modification.

**Use it when:** you expect many interchangeable implementations, especially ones added by other teams or loaded from separate modules.
**Watch out:** a class only registers when its module is **imported**. Plugins in separate files must be imported somewhere, for example in a package's `__init__.py`.

## 3. Builder

**Problem:** an object has many optional settings, and a constructor with ten parameters is hard to read and easy to get wrong.

**First, check whether you need a Builder at all.** In Python, keyword arguments with defaults (or a `dataclass`) solve most of this:

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class HttpRequest:
    url: str
    method: str = "GET"
    headers: dict[str, str] = field(default_factory=dict)
    timeout: float = 10.0
    retries: int = 0


request = HttpRequest("https://api.example.com/users", timeout=5, retries=3)
print(request)
```

Output:

```text
HttpRequest(url='https://api.example.com/users', method='GET', headers={}, timeout=5, retries=3)
```

**A real Builder** earns its place when the object is assembled **step by step**, possibly in different parts of the program, or when the steps must be validated together at the end. Each method returns `self` so calls can be chained (a "fluent" interface):

```python
class QueryBuilder:
    def __init__(self, table: str):
        self._table = table
        self._columns: list[str] = ["*"]
        self._conditions: list[str] = []
        self._limit: int | None = None

    def select(self, *columns: str) -> "QueryBuilder":
        self._columns = list(columns)
        return self

    def where(self, condition: str) -> "QueryBuilder":
        self._conditions.append(condition)
        return self

    def limit(self, n: int) -> "QueryBuilder":
        if n <= 0:
            raise ValueError("limit must be positive")
        self._limit = n
        return self

    def build(self) -> str:
        sql = f"SELECT {', '.join(self._columns)} FROM {self._table}"
        if self._conditions:
            sql += " WHERE " + " AND ".join(self._conditions)
        if self._limit:
            sql += f" LIMIT {self._limit}"
        return sql


query = (
    QueryBuilder("orders")
    .select("id", "amount")
    .where("status = 'paid'")
    .where("amount > 100")
    .limit(10)
    .build()
)
print(query)
```

Output:

```text
SELECT id, amount FROM orders WHERE status = 'paid' AND amount > 100 LIMIT 10
```

**Use it when:** construction happens in stages or needs final validation.
**Avoid it when:** keyword arguments would do. That's most of the time in Python.
**Security note:** this toy builder pastes strings into SQL. Real code must use parameterized queries to avoid SQL injection.

## 4. Singleton

**Problem:** you want exactly one shared instance of something: a configuration object, a connection pool, a logger.

**Pythonic solution: use a module.** Python imports a module only once, so any object created at module level is shared by everyone who imports it.

```python
# settings.py
class Settings:
    def __init__(self):
        self.debug = False
        self.database_url = "sqlite:///app.db"

settings = Settings()   # the one shared instance

# anywhere else:
# from settings import settings
```

If the object is expensive to create and you want it built only when first needed, use `functools.cache` on a function:

```python
from functools import cache


class ConnectionPool:
    def __init__(self):
        print("Creating the connection pool (expensive!)")


@cache
def get_pool() -> ConnectionPool:
    return ConnectionPool()


a = get_pool()
b = get_pool()
print("Same object:", a is b)
```

Output:

```text
Creating the connection pool (expensive!)
Same object: True
```

**Watch out with threads:** `@cache` doesn't lock while the function runs. If two threads make the first call at the same moment, both can create an object. Call `get_pool()` once at startup, before you start any threads.

**Why Singletons are often a mistake:** they are global state in disguise. Any code can change them, tests interfere with each other, and dependencies become hidden. Prefer creating one instance at startup and **passing it in** where needed (see [Dependency Injection](#18-dependency-injection)).
**Avoid:** the metaclass or `__new__`-overriding Singleton recipes you will find online. They are clever, and harder to read and test than a module-level object.

---

# Structural Patterns

Structural patterns are about **how objects fit together**.

## 5. Decorator

**Problem:** you want to add the same extra behavior (retries, logging, timing, access checks) to many functions without copying code into each one.

**Pythonic solution:** Python has decorator syntax built in. A decorator is a function that takes a function and returns a new function that wraps it. Always use `functools.wraps` so the wrapped function keeps its name and docstring.

```python
import functools


def retry(times: int, exceptions: tuple[type[Exception], ...] = (Exception,)):
    """Retry the decorated function up to `times` attempts."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as error:
                    print(f"  attempt {attempt} failed: {error}")
                    if attempt == times:
                        raise
        return wrapper
    return decorator


calls = {"count": 0}


@retry(times=3, exceptions=(ConnectionError,))
def fetch_data() -> str:
    """Pretend network call that fails twice, then works."""
    calls["count"] += 1
    if calls["count"] < 3:
        raise ConnectionError("network blip")
    return "data!"


print(fetch_data())
print("Name kept by functools.wraps:", fetch_data.__name__)
```

Output:

```text
  attempt 1 failed: network blip
  attempt 2 failed: network blip
data!
Name kept by functools.wraps: fetch_data
```

Notice that `retry` only catches `ConnectionError`. Retrying on **every** error is a common bug: a typo or bad data will fail the same way every time, so retrying just wastes time and delays the real error.

**Built-in decorators worth knowing:** `@functools.cache`, `@functools.lru_cache(maxsize=...)`, `@property`, `@staticmethod`, `@classmethod`, `@dataclass`, `@contextlib.contextmanager`.

**Use it when:** the same "wrapping" behavior applies to many functions.
**Watch out:** stacking many decorators makes stack traces harder to follow. Keep each decorator small and focused.

## 6. Adapter

**Problem:** you have code that expects one interface, and a class (often from a third-party library) that provides the same ability with different method names or arguments.

**Solution:** write a small wrapper class that translates between them.

```python
# Your code expects anything with .send(to, message)
class EmailNotifier:
    def send(self, to: str, message: str) -> None:
        print(f"Email to {to}: {message}")


# A third-party SMS library you can't change, with a different interface
class ThirdPartySmsClient:
    def deliver_text(self, phone_number: str, body: str, priority: int = 1) -> None:
        print(f"SMS to {phone_number} (priority {priority}): {body}")


class SmsAdapter:
    """Makes ThirdPartySmsClient look like a notifier with .send()."""

    def __init__(self, client: ThirdPartySmsClient):
        self._client = client

    def send(self, to: str, message: str) -> None:
        self._client.deliver_text(phone_number=to, body=message)


def alert_all(notifiers, message: str) -> None:
    for notifier, recipient in notifiers:
        notifier.send(recipient, message)


alert_all(
    [
        (EmailNotifier(), "ops@example.com"),
        (SmsAdapter(ThirdPartySmsClient()), "+1-555-0100"),
    ],
    "Disk usage above 90%",
)
```

Output:

```text
Email to ops@example.com: Disk usage above 90%
SMS to +1-555-0100 (priority 1): Disk usage above 90%
```

**Use it when:** integrating code you don't control, or swapping one vendor library for another.
**Benefit:** if you later change SMS vendors, only the adapter changes; `alert_all` never does.

## 7. Facade

**Problem:** doing one common task requires calling several classes in the right order with the right arguments. Every caller repeats that sequence and has to understand all the parts.

**Solution:** one class or function that offers a simple interface for the common case and hides the steps behind it.

```python
class Inventory:
    def reserve(self, item: str, qty: int) -> None:
        print(f"Reserved {qty} x {item}")


class Payments:
    def charge(self, customer: str, amount: float) -> str:
        print(f"Charged {customer} ${amount:.2f}")
        return "txn-001"


class Shipping:
    def schedule(self, customer: str, item: str) -> str:
        print(f"Scheduled shipping of {item} to {customer}")
        return "ship-777"


class OrderService:
    """Facade: one call to place an order."""

    def __init__(self):
        self.inventory = Inventory()
        self.payments = Payments()
        self.shipping = Shipping()

    def place_order(self, customer: str, item: str, qty: int, price: float) -> dict:
        self.inventory.reserve(item, qty)
        txn = self.payments.charge(customer, qty * price)
        tracking = self.shipping.schedule(customer, item)
        return {"transaction": txn, "tracking": tracking}


print(OrderService().place_order("ana", "keyboard", 2, 49.99))
```

Output:

```text
Reserved 2 x keyboard
Charged ana $99.98
Scheduled shipping of keyboard to ana
{'transaction': 'txn-001', 'tracking': 'ship-777'}
```

**Use it when:** many callers need the same multi-step workflow.
**Note:** a facade doesn't hide the subsystem. Advanced callers can still use `Inventory` directly when they need more control.

## 8. Proxy / Lazy Loading

**Problem:** an object is expensive to create or load (a large file, a database connection, a machine-learning model), and many program runs never use it.

**Pythonic solution:** `functools.cached_property` computes a value on first access and stores it on the instance. Later accesses are free.

```python
from functools import cached_property


class Report:
    def __init__(self, path: str):
        self.path = path

    @cached_property
    def data(self) -> list[int]:
        print(f"Loading {self.path} (slow!)")
        return [5, 3, 8, 1]

    def total(self) -> int:
        return sum(self.data)

    def maximum(self) -> int:
        return max(self.data)


report = Report("sales.csv")
print("Report created; nothing loaded yet")
print("Total:", report.total())
print("Max:", report.maximum())   # uses the cached data, no second load
```

Output:

```text
Report created; nothing loaded yet
Loading sales.csv (slow!)
Total: 17
Max: 8
```

A **proxy** can also control access. It has the same methods as the real object, so callers don't notice the difference. This one checks permission first, then forwards the call:

```python
class Documents:
    def read(self, name: str) -> str:
        return f"contents of {name}"

    def delete(self, name: str) -> str:
        return f"{name} deleted"


class DocumentsProxy:
    """Same methods as Documents, but only admins can delete."""

    def __init__(self, real: Documents, role: str):
        self._real = real
        self._role = role

    def read(self, name: str) -> str:
        return self._real.read(name)

    def delete(self, name: str) -> str:
        if self._role != "admin":
            raise PermissionError(f"{self._role} can't delete {name}")
        return self._real.delete(name)


docs = DocumentsProxy(Documents(), role="student")
print(docs.read("notes.txt"))
try:
    docs.delete("notes.txt")
except PermissionError as error:
    print("Blocked:", error)

print(DocumentsProxy(Documents(), role="admin").delete("notes.txt"))
```

Output:

```text
contents of notes.txt
Blocked: student can't delete notes.txt
notes.txt deleted
```

**Proxy, Adapter, Decorator or Facade?** All four put one object in front of another:

| Pattern | What it changes |
|---|---|
| Proxy | Same methods; controls **whether or when** the real object is used |
| Adapter | **Different** method names or arguments, so two pieces of code fit together |
| Decorator | Same methods; **adds** behavior such as logging or retries |
| Facade | **Fewer, simpler** methods in front of several objects |

**Use it when:** something is expensive and not always needed.
**Watch out:** `cached_property` doesn't refresh. If the underlying data can change, you need explicit invalidation (`del report.data`) or a different design.

## 9. Composite

**Problem:** you have a tree of things, such as folders containing files and other folders, and you want to treat a single item and a group of items the same way.

**Solution:** give leaves and containers the same method. A container's method calls the same method on its children.

```python
from dataclasses import dataclass, field


@dataclass
class File:
    name: str
    size: int

    def total_size(self) -> int:
        return self.size


@dataclass
class Folder:
    name: str
    children: list["File | Folder"] = field(default_factory=list)

    def total_size(self) -> int:
        return sum(child.total_size() for child in self.children)


project = Folder("project", [
    File("README.md", 2),
    Folder("src", [File("app.py", 10), File("utils.py", 4)]),
    Folder("data", [File("big.csv", 500)]),
])

print("Project size:", project.total_size())
print("src size:", project.children[1].total_size())
```

Output:

```text
Project size: 516
src size: 14
```

**Use it when:** your data is naturally a tree: file systems, UI widgets, org charts, nested config, expression trees.

---

# Behavioral Patterns

Behavioral patterns are about **how objects share work and communicate**.

## 10. Strategy

**Problem:** you need to choose between several ways of doing the same job (pricing rules, sorting rules, compression formats), and the choice is made at runtime.

**Pythonic solution: pass a function.** No class hierarchy needed.

```python
from typing import Callable

PricingRule = Callable[[float], float]


def regular(price: float) -> float:
    return price


def sale(price: float) -> float:
    return price * 0.8


def clearance(price: float) -> float:
    return max(price * 0.5, 1.0)


def checkout(prices: list[float], rule: PricingRule) -> float:
    return round(sum(rule(p) for p in prices), 2)


cart = [20.0, 35.5, 1.5]
for rule in (regular, sale, clearance):
    print(f"{rule.__name__:>9}: ${checkout(cart, rule)}")
```

Output:

```text
  regular: $57.0
     sale: $45.6
clearance: $28.75
```

**When strategies need settings or several methods,** use classes that share a `Protocol`. A `Protocol` describes the methods an object must have, without forcing it to inherit from anything (duck typing with type-checker support):

```python
from typing import Protocol


class Compressor(Protocol):
    def compress(self, data: bytes) -> bytes: ...


class NoCompression:
    def compress(self, data: bytes) -> bytes:
        return data


class ZlibCompression:
    def __init__(self, level: int = 6):
        self.level = level

    def compress(self, data: bytes) -> bytes:
        import zlib
        return zlib.compress(data, self.level)


def save(data: bytes, compressor: Compressor) -> int:
    return len(compressor.compress(data))


payload = b"hello " * 1000
print("none:", save(payload, NoCompression()), "bytes")
print("zlib:", save(payload, ZlibCompression(level=9)), "bytes")
```

Output:

```text
none: 6000 bytes
zlib: 41 bytes
```

**Use it when:** behavior varies and you want to choose it from config or at runtime, or swap it in tests.

## 11. Template Method

**Problem:** several processes share the same overall steps in the same order, but individual steps differ. Example: every data pipeline does extract, then validate, then transform, then load.

**Solution:** a base class defines the fixed sequence in one method, and subclasses implement the individual steps. Use `abc.ABC` so forgetting a step fails immediately.

```python
from abc import ABC, abstractmethod


class Pipeline(ABC):
    def run(self) -> None:
        """The template: fixed order of steps."""
        data = self.extract()
        self.validate(data)
        data = self.transform(data)
        self.load(data)
        print(f"{type(self).__name__} finished: {len(data)} rows")

    @abstractmethod
    def extract(self) -> list[dict]: ...

    def validate(self, data: list[dict]) -> None:   # shared default, can be overridden
        if not data:
            raise ValueError("no data extracted")

    @abstractmethod
    def transform(self, data: list[dict]) -> list[dict]: ...

    @abstractmethod
    def load(self, data: list[dict]) -> None: ...


class OrdersPipeline(Pipeline):
    def extract(self):
        return [{"id": 1, "amount": "10.5"}, {"id": 2, "amount": "-3"}]

    def transform(self, data):
        return [{**row, "amount": float(row["amount"])} for row in data if float(row["amount"]) > 0]

    def load(self, data):
        print("Loading:", data)


OrdersPipeline().run()


class BrokenPipeline(Pipeline):
    def extract(self):
        return []


try:
    BrokenPipeline()
except TypeError as error:
    print("Error:", error)
```

Output:

```text
Loading: [{'id': 1, 'amount': 10.5}]
OrdersPipeline finished: 1 rows
Error: Can't instantiate abstract class BrokenPipeline without an implementation for abstract methods 'load', 'transform'
```

(The exact wording of the error message varies between Python versions.)

**Use it when:** the order of steps must stay the same and only the details vary.
**Alternative:** if subclasses differ in just one or two steps, passing functions (Strategy) is often simpler than inheritance.

## 12. Observer

**Problem:** when something happens (an order is placed, a file arrives, a job fails), several unrelated parts of the program need to react. You don't want the code that raises the event to know about every listener.

**Pythonic solution:** keep a list of callback functions per event name.

```python
from collections import defaultdict
from typing import Callable


class EventBus:
    def __init__(self):
        self._listeners: defaultdict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, event: str, callback: Callable) -> None:
        self._listeners[event].append(callback)

    def publish(self, event: str, **data) -> None:
        for callback in self._listeners[event]:
            callback(**data)


bus = EventBus()
bus.subscribe("order_placed", lambda order_id, total: print(f"Email: thanks for order {order_id}"))
bus.subscribe("order_placed", lambda order_id, total: print(f"Analytics: revenue +{total}"))
bus.subscribe("order_placed", lambda order_id, total: print(f"Warehouse: pick order {order_id}"))

bus.publish("order_placed", order_id=42, total=99.5)
```

Output:

```text
Email: thanks for order 42
Analytics: revenue +99.5
Warehouse: pick order 42
```

**Use it when:** one event has many independent reactions, and you want to add reactions without touching the publisher.
**Watch out:** if one listener raises an exception, the remaining listeners in this simple version won't run. Production event buses catch and log errors per listener. Event-driven code is also harder to trace, because "who reacts to this?" isn't visible at the call site.
**At larger scale,** the same pattern becomes message queues and pub/sub services (SNS, Kafka).

## 13. Command

**Problem:** you want to treat actions as data: queue them, log them, retry them, or **undo** them.

**Solution:** wrap each action in an object with an `execute` method (and `undo` when needed).

```python
from dataclasses import dataclass


@dataclass
class Document:
    text: str = ""


@dataclass
class AppendText:
    doc: Document
    addition: str

    def execute(self) -> None:
        self.doc.text += self.addition

    def undo(self) -> None:
        self.doc.text = self.doc.text[: -len(self.addition)]


class Editor:
    def __init__(self):
        self.history: list[AppendText] = []

    def run(self, command: AppendText) -> None:
        command.execute()
        self.history.append(command)

    def undo(self) -> None:
        if self.history:
            self.history.pop().undo()


doc = Document()
editor = Editor()
editor.run(AppendText(doc, "Hello"))
editor.run(AppendText(doc, ", world"))
print(repr(doc.text))
editor.undo()
print(repr(doc.text))
```

Output:

```text
'Hello, world'
'Hello'
```

**Use it when:** you need undo/redo, a job queue, an audit log of actions, or "record now, run later".
**Simpler alternative:** if you only need to run things later (no undo), a plain function or `functools.partial(func, arg)` is already a command object.

## 14. Iterator / Generator Pipeline

**Problem:** you need to process a lot of data, more than fits in memory, as a series of steps: read, filter, transform.

**Pythonic solution:** generators. A function with `yield` produces items **one at a time, only when asked**. Chaining generators gives you a memory-efficient pipeline.

```python
def read_lines(lines):
    for line in lines:          # in real code: `for line in open(path):`
        yield line.strip()


def parse(lines):
    for line in lines:
        user, action, amount = line.split(",")
        yield {"user": user, "action": action, "amount": float(amount)}


def only(action, records):
    return (r for r in records if r["action"] == action)   # generator expression


raw = [
    "ana,purchase,30.0",
    "raj,refund,10.0",
    "lee,purchase,12.5",
    "ana,purchase,7.5",
]

pipeline = only("purchase", parse(read_lines(raw)))
print("Nothing has run yet, it is just a", type(pipeline).__name__)
print("Total purchases:", sum(r["amount"] for r in pipeline))
```

Output:

```text
Nothing has run yet, it is just a generator
Total purchases: 50.0
```

Each line flows through all the steps before the next line is read, so memory use stays flat whether the file has 10 lines or 10 million.

**Know `itertools`:** `islice` (take the first N), `chain` (join iterables), `groupby`, `batched` (Python 3.12+; chunks of N).
**Watch out:** a generator can be consumed **only once**. Loop over it a second time and you get nothing.

## 15. Chain of Responsibility

**Problem:** a request should go through a series of checks or handlers, each of which may stop it, change it, or pass it on: validation rules, request middleware, approval levels.

**Pythonic solution:** a list of handler functions run in order.

```python
class ValidationError(Exception):
    pass


def require_email(user: dict) -> dict:
    if "@" not in user.get("email", ""):
        raise ValidationError("invalid email")
    return user


def normalize_name(user: dict) -> dict:
    return {**user, "name": user["name"].strip().title()}


def check_age(user: dict) -> dict:
    if user.get("age", 0) < 18:
        raise ValidationError("must be 18 or older")
    return user


HANDLERS = [require_email, normalize_name, check_age]


def process(user: dict) -> dict:
    for handler in HANDLERS:
        user = handler(user)
    return user


print(process({"name": "  ana silva ", "email": "ana@example.com", "age": 30}))

for bad in ({"name": "x", "email": "nope", "age": 30}, {"name": "y", "email": "y@x.com", "age": 15}):
    try:
        process(bad)
    except ValidationError as error:
        print("Rejected:", error)
```

Output:

```text
{'name': 'Ana Silva', 'email': 'ana@example.com', 'age': 30}
Rejected: invalid email
Rejected: must be 18 or older
```

**Use it when:** steps should be easy to add, remove or reorder, often from configuration.
**Real-world examples:** web framework middleware, logging handlers, data-quality rule lists.

## 16. State

**Problem:** an object behaves differently depending on its current state, and long `if state == ...` chains spread across every method. Worse, invalid transitions (shipping an unpaid order) slip through.

**Solution:** define the states and the allowed transitions in one place.

```python
from enum import Enum


class OrderState(Enum):
    NEW = "new"
    PAID = "paid"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"


ALLOWED = {
    OrderState.NEW: {OrderState.PAID, OrderState.CANCELLED},
    OrderState.PAID: {OrderState.SHIPPED, OrderState.CANCELLED},
    OrderState.SHIPPED: set(),
    OrderState.CANCELLED: set(),
}


class Order:
    def __init__(self):
        self.state = OrderState.NEW

    def move_to(self, new_state: OrderState) -> None:
        if new_state not in ALLOWED[self.state]:
            raise ValueError(f"Cannot go from {self.state.value} to {new_state.value}")
        print(f"{self.state.value} -> {new_state.value}")
        self.state = new_state


order = Order()
order.move_to(OrderState.PAID)
order.move_to(OrderState.SHIPPED)
try:
    order.move_to(OrderState.CANCELLED)
except ValueError as error:
    print("Error:", error)
```

Output:

```text
new -> paid
paid -> shipped
Error: Cannot go from shipped to cancelled
```

The transition table is easy to read, review and test. When each state also needs very different **behavior** (not just different allowed moves), give each state its own class with the same methods, and have the object delegate to its current state.

**Use it when:** something has a lifecycle: orders, jobs (`PENDING → RUNNING → DONE/FAILED`), connections, workflows.

## 17. Context Manager

**Problem:** a resource must be released no matter what happens (a file closed, a lock released, a transaction committed or rolled back), even if an exception is raised halfway through.

**Pythonic solution:** the `with` statement. `contextlib.contextmanager` turns a generator into a context manager: code before `yield` is setup, code after it is cleanup.

```python
from contextlib import contextmanager


class FakeConnection:
    def commit(self):
        print("COMMIT")

    def rollback(self):
        print("ROLLBACK")


@contextmanager
def transaction(conn):
    print("BEGIN")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


conn = FakeConnection()

with transaction(conn):
    print("  insert row 1")

try:
    with transaction(conn):
        print("  insert row 2")
        raise RuntimeError("disk full")
except RuntimeError as error:
    print("Handled:", error)
```

Output:

```text
BEGIN
  insert row 1
COMMIT
BEGIN
  insert row 2
ROLLBACK
Handled: disk full
```

The same thing as a class uses `__enter__` and `__exit__`. That's useful when the manager also holds state or has other methods.

**Built-in ones to use:** `open()`, `threading.Lock()`, `tempfile.TemporaryDirectory()`, `contextlib.suppress(...)`, `contextlib.ExitStack` (manage a variable number of resources).
**Use it when:** there's a "setup, then always clean up" pair. If you write `try/finally` for cleanup more than once, make a context manager.

## 18. Dependency Injection

**Problem:** a class creates its own dependencies inside (`self.db = PostgresDatabase()`), so you can't test it without a real database, and you can't switch implementations without editing the class.

**Solution:** pass dependencies in through the constructor. That's all Dependency Injection is in Python; no framework is required.

```python
from typing import Protocol


class UserRepository(Protocol):
    def get_email(self, user_id: int) -> str: ...


class EmailSender(Protocol):
    def send(self, to: str, subject: str) -> None: ...


class WelcomeService:
    def __init__(self, users: UserRepository, mailer: EmailSender):
        self.users = users        # injected, not created here
        self.mailer = mailer

    def welcome(self, user_id: int) -> None:
        self.mailer.send(self.users.get_email(user_id), "Welcome aboard!")


# --- In tests: simple fakes, no database or email server needed ---
class FakeUsers:
    def get_email(self, user_id: int) -> str:
        return f"user{user_id}@example.com"


class RecordingMailer:
    def __init__(self):
        self.sent: list[tuple[str, str]] = []

    def send(self, to: str, subject: str) -> None:
        self.sent.append((to, subject))


mailer = RecordingMailer()
WelcomeService(FakeUsers(), mailer).welcome(7)
print(mailer.sent)
assert mailer.sent == [("user7@example.com", "Welcome aboard!")]
print("Test passed")
```

Output:

```text
[('user7@example.com', 'Welcome aboard!')]
Test passed
```

In production you would write `WelcomeService(PostgresUsers(pool), SmtpMailer(config))` once at startup, often in `main()`. This is sometimes called the "composition root".

**Use it when:** a class talks to anything external: databases, APIs, files, clocks, random numbers.
**Biggest payoff:** fast, reliable unit tests.

## 19. Single Dispatch

**Problem:** one operation must behave differently depending on the **type** of its argument, and a long `isinstance` chain is growing. (This is Python's lightweight answer to the classic Visitor pattern.)

**Pythonic solution:** `functools.singledispatch` chooses the implementation based on the type of the first argument.

```python
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import singledispatch


@singledispatch
def to_json_value(value):
    raise TypeError(f"Can't serialize {type(value).__name__}")


@to_json_value.register
def _(value: str):
    return value


@to_json_value.register(int)
@to_json_value.register(float)
def _(value):
    return value


@to_json_value.register
def _(value: Decimal):
    return str(value)          # keep precision, don't convert to float


@to_json_value.register
def _(value: date):
    return value.isoformat()


@to_json_value.register
def _(value: list):
    return [to_json_value(item) for item in value]


print(to_json_value([1, "a", Decimal("19.99"), date(2026, 12, 10)]))


@dataclass
class Point:
    x: int
    y: int


try:
    to_json_value(Point(1, 2))
except TypeError as error:
    print("Error:", error)
```

Output:

```text
[1, 'a', '19.99', '2026-12-10']
Error: Can't serialize Point
```

New types can be supported later, even from another module, by registering another implementation. The original function never changes. For methods inside a class, use `functools.singledispatchmethod`.

**Use it when:** you convert, format or process values of many different types.

## 20. Null Object

**Problem:** an optional collaborator (a logger, a cache, a metrics client) leads to `if self.logger is not None:` checks everywhere.

**Solution:** a do-nothing object with the same methods, used as the default.

```python
class PrintLogger:
    def info(self, message: str) -> None:
        print("INFO:", message)


class NullLogger:
    def info(self, message: str) -> None:
        pass   # deliberately does nothing


class Importer:
    def __init__(self, logger=None):
        self.logger = logger or NullLogger()   # never None after this line

    def run(self, rows: list) -> int:
        self.logger.info(f"importing {len(rows)} rows")   # no None check needed
        return len(rows)


print(Importer().run([1, 2, 3]))
print(Importer(PrintLogger()).run([1, 2]))
```

Output:

```text
3
INFO: importing 2 rows
2
```

**Use it when:** "do nothing" is a sensible default behavior.
**Avoid it when:** a missing object is actually an error. Then fail loudly instead of silently doing nothing.

---

# Interfaces

## 21. Interface

**Problem:** your code should work with any payment method, storage or notifier, as long as it has the right methods.

**Solution:** an **interface** is a list of methods that a class promises to have. Python has no `interface` keyword. You use an abstract base class (`ABC`) or a `Protocol`.

```python
from abc import ABC, abstractmethod


class PaymentMethod(ABC):            # the interface
    @abstractmethod
    def pay(self, amount: float) -> str: ...


class Card(PaymentMethod):
    def pay(self, amount: float) -> str:
        return f"paid ${amount:.2f} by card"


class GiftVoucher(PaymentMethod):
    def pay(self, amount: float) -> str:
        return f"paid ${amount:.2f} with a voucher"


class Cash(PaymentMethod):           # forgot to write pay()
    pass


def checkout(method: PaymentMethod, amount: float) -> None:
    print(method.pay(amount))        # doesn't care which class it gets


checkout(Card(), 25)
checkout(GiftVoucher(), 10)

try:
    Cash()
except TypeError:
    print("Cash can't be created: pay() is missing")
```

Output:

```text
paid $25.00 by card
paid $10.00 with a voucher
Cash can't be created: pay() is missing
```

| Use | When |
|---|---|
| `ABC` | You own the classes, and want an error as soon as a method is missing |
| `Protocol` | The classes come from elsewhere and can't inherit from yours. A type checker such as mypy checks the methods. |

**Use it when:** you have, or expect, two or more classes that do the same job.
**Avoid it when:** there's only one class. Add the interface when the second one arrives.
**More detail:** [Abstract Base Classes and Protocols](python_oop.md#10-abstract-base-classes-and-protocols), and eight larger examples in [oops-implementation](../quick101/oops-implementation/).

---

# Concurrency Patterns

Concurrency patterns are about **doing several things at once** without losing or mixing up work.

## 22. Producer-Consumer

**Problem:** one part of a program creates work faster (or slower) than another part can handle it. Think of a kitchen: the waiter adds orders, and the cook takes them in turn.

**Pythonic solution:** put a `queue.Queue` between them. It's safe to share between threads, so you don't need your own lock.

```python
import queue
import threading

STOP = object()                      # a special item that means "no more work"
orders = queue.Queue(maxsize=2)      # at most 2 orders can wait
served = []


def waiter() -> None:                # producer
    for dish in ["soup", "pasta", "salad", "cake"]:
        orders.put(dish)             # waits here if the queue is full
    orders.put(STOP)


def cook() -> None:                  # consumer
    while True:
        dish = orders.get()          # waits here if the queue is empty
        if dish is STOP:
            break
        served.append(f"cooked {dish}")


threads = [threading.Thread(target=waiter), threading.Thread(target=cook)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()                    # wait for both to finish

print(served)
```

Output:

```text
['cooked soup', 'cooked pasta', 'cooked salad', 'cooked cake']
```

**How it works:**

- `put()` adds an item and `get()` takes the oldest one. First in, first out.
- `maxsize` slows down a fast producer. Without it, waiting work can fill the memory.
- `STOP` tells the consumer to finish. Without it, `get()` waits forever and the program never ends.

**Use it when:** reading and processing run at different speeds: reading files, downloading pages, saving log messages.

## 23. Multiple Producers and Consumers

**Problem:** one consumer is too slow, or work arrives from several places.

**Solution:** the same queue, with more threads. The new question is **when to stop**: only after *every* producer has finished, and then once *for each* consumer.

```python
import queue
import threading

STOP = object()
PRODUCERS, CONSUMERS = 2, 3

tasks = queue.Queue(maxsize=5)
results = queue.Queue()              # also a Queue, so many threads can add to it


def producer(name: str) -> None:
    for number in range(1, 5):
        tasks.put((name, number))


def consumer() -> None:
    while True:
        task = tasks.get()
        if task is STOP:
            break
        name, number = task
        try:
            results.put((name, number, number * number))
        except Exception as error:   # one bad task must not stop this consumer
            results.put((name, number, error))


producers = [threading.Thread(target=producer, args=(f"P{i}",)) for i in range(PRODUCERS)]
consumers = [threading.Thread(target=consumer) for _ in range(CONSUMERS)]

for thread in producers + consumers:
    thread.start()

for thread in producers:             # 1. wait until all the work has been added
    thread.join()
for _ in consumers:                  # 2. send one STOP for each consumer
    tasks.put(STOP)
for thread in consumers:             # 3. wait until all the work is done
    thread.join()

done = sorted(results.get() for _ in range(results.qsize()))
print(len(done), "tasks done")
print(done[:4])
```

Output:

```text
8 tasks done
[('P0', 1, 1), ('P0', 2, 4), ('P0', 3, 9), ('P0', 4, 16)]
```

**Watch out:**

- **Order isn't kept.** With several consumers, tasks finish in any order. Give each task a number and sort at the end, as above.
- **Send one `STOP` per consumer.** Each consumer takes only one, so with too few the program never ends.
- **Send `STOP` after the producers finish.** Otherwise work added later is never done.
- **Python 3.13 or later:** you can call `tasks.shutdown()` instead of sending `STOP`. When the queue is empty, `get()` then raises `queue.ShutDown`.

**Use processes instead of threads** when the work is heavy calculation. Replace `queue.Queue` with `multiprocessing.Queue`, and use a simple stop value such as `None`, because `STOP is STOP` isn't true in another process.

**More examples:** [Python Threading & Locks Guide](python_threading_locks_guide.md).

## 24. Threads and Thread Pool

**Problem:** a program spends most of its time waiting, for example for 100 web pages. Doing them one by one is slow, but starting 100 threads by hand is wasteful and hard to manage.

**First, plain threads.** You start each one, and `join()` waits for it:

```python
import threading


def greet(name: str) -> None:
    messages.append(f"hello {name}")


messages = []
threads = [threading.Thread(target=greet, args=(name,)) for name in ("Ana", "Raj")]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()

print(sorted(messages))
```

Output:

```text
['hello Ana', 'hello Raj']
```

**Pythonic solution: a thread pool.** `ThreadPoolExecutor` keeps a few threads and gives each one a new task when it's free. It also returns results and errors, which plain threads don't.

```python
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def download(page: int) -> str:
    time.sleep(0.2)                  # pretend to wait for a website
    if page == 3:
        raise ConnectionError("page 3 is down")
    return f"page {page}"


start = time.perf_counter()
pages, errors = [], []

with ThreadPoolExecutor(max_workers=5) as pool:      # waits for all tasks at the end
    futures = [pool.submit(download, page) for page in range(1, 6)]
    for future in as_completed(futures):             # in the order they finish
        try:
            pages.append(future.result())            # raises the task's error here
        except ConnectionError as error:
            errors.append(str(error))

print(sorted(pages))
print("Errors:", errors)
print("Faster than one by one (1.0 s):", time.perf_counter() - start < 0.8)
```

Output:

```text
['page 1', 'page 2', 'page 4', 'page 5']
Errors: ['page 3 is down']
Faster than one by one (1.0 s): True
```

**Which one to use?**

| Work | Use | Why |
|---|---|---|
| Waiting: web pages, databases, files | `ThreadPoolExecutor` | Other threads run while one waits |
| Heavy calculation | `ProcessPoolExecutor` | In standard Python, only one thread runs Python code at a time (the GIL) |
| Thousands of network calls | `asyncio` | Tasks are lighter than threads, but the libraries must support `async` |
| Results in the same order as the input | `pool.map(download, pages)` | `as_completed` returns them as they finish |

**Watch out:**

- **Check every result.** If you never call `future.result()`, errors stay hidden.
- **Protect shared data.** `count += 1` from several threads can lose updates. Use `with lock:`, or let each task return its result.
- **Processes need a guard.** Put the code that starts a `ProcessPoolExecutor` under `if __name__ == "__main__":`. Without it, the program fails on Windows and macOS, and on Linux from Python 3.14.

## 25. Object Pool

**Problem:** some objects are slow to create, such as database connections. Creating one for every request is slow, and sharing a single one between threads may not be safe.

**Solution:** create a few at the start. Borrow one, use it, and give it back. A `queue.Queue` does the hard part: if all are in use, the next caller waits.

```python
import queue
from contextlib import contextmanager
from functools import cache


class Connection:
    created = 0

    def __init__(self):
        Connection.created += 1
        self.name = f"connection-{Connection.created}"

    def run(self, sql: str) -> str:
        return f"{self.name} ran {sql}"


class ConnectionPool:
    def __init__(self, size: int):
        self._free = queue.Queue()
        for _ in range(size):
            self._free.put(Connection())

    @contextmanager
    def borrow(self, timeout: float = 5):
        connection = self._free.get(timeout=timeout)   # waits; raises queue.Empty if none is free in time
        try:
            yield connection
        finally:
            self._free.put(connection)                 # always give it back, even after an error


@cache
def get_pool() -> ConnectionPool:                      # one shared pool for the whole program
    return ConnectionPool(size=2)


for number in range(1, 5):
    with get_pool().borrow() as connection:
        print(connection.run(f"query {number}"))

print("Connections created:", Connection.created)
```

Output:

```text
connection-1 ran query 1
connection-2 ran query 2
connection-1 ran query 3
connection-2 ran query 4
Connections created: 2
```

Four queries used only two connections.

**Is `@cache` a pool?** Not by itself. It solves a related problem:

| | `@cache` | Object pool |
|---|---|---|
| What it keeps | One **result** for each set of arguments | Several **objects** to lend out |
| Who gets it | Everyone gets the **same** object | One borrower at a time |
| Good for | Repeated calculations, one shared object | Connections, and other objects that only one thread should use at a time |

Above, `@cache` makes sure there's **one pool**, and the pool lends out the **connections**. If you put `@cache` directly on a function that opens a connection, every thread gets the same connection.

`@cache` on its own is ideal for repeated calculations:

```python
from functools import cache


@cache
def fibonacci(n: int) -> int:
    return n if n < 2 else fibonacci(n - 1) + fibonacci(n - 2)


print(fibonacci(80))                 # instant; without @cache this would take years
print(fibonacci.cache_info())
```

Output:

```text
23416728348467685
CacheInfo(hits=78, misses=81, maxsize=None, currsize=81)
```

**Watch out:**

- `@cache` never removes anything. Use `@lru_cache(maxsize=1000)` when there can be many different arguments.
- `@cache` arguments must be hashable: a tuple works, a list doesn't.
- With threads, call `get_pool()` once before starting them (see [Singleton](#4-singleton)).

**In real projects, use a ready-made pool.** SQLAlchemy and psycopg have one for connections, and `ThreadPoolExecutor` is a pool of threads. They also replace broken connections, which this small example doesn't.

---

# Choosing a Pattern

| If you find yourself... | Try |
|---|---|
| Writing `if kind == "a": A() elif kind == "b": B()` | Factory (dict of classes) |
| Editing a central dict every time someone adds a class | Registry with `__init_subclass__` |
| Writing constructors with many optional arguments | `dataclass` with defaults; Builder only for step-by-step assembly |
| Copying the same try/except, logging or timing code into many functions | Decorator |
| Wrapping a third-party class to match your method names | Adapter |
| Repeating the same 5-step sequence of calls in many places | Facade |
| Loading something expensive that is often unused | `cached_property` / Proxy |
| Writing `if mode == ...` to choose an algorithm | Strategy (pass a function) |
| Building several classes with the same steps in the same order | Template Method |
| Making one function call five unrelated modules after an event | Observer |
| Needing undo, a job queue, or an action log | Command |
| Loading a whole file into a list just to loop over it | Generator pipeline |
| Running a list of checks or middleware in order | Chain of Responsibility |
| Scattering `if self.status == ...` across methods | State (enum + transition table) |
| Writing `try/finally` cleanup more than once | Context manager |
| Unable to test a class without a real database or API | Dependency Injection |
| Growing a long `isinstance` chain | `singledispatch` |
| Writing `if self.x is not None` everywhere | Null Object |
| Accepting several classes that do the same job | Interface (`ABC` or `Protocol`) |
| Creating work and processing it at different speeds | Producer-Consumer (`queue.Queue`) |
| Waiting for many web pages, files or queries one by one | Thread pool |
| Opening a new connection for every request | Object pool |
| Repeating the same slow calculation | `@cache` |

---

# Anti-Patterns to Avoid

- **Patterns for their own sake.** A three-class Strategy hierarchy for something a function does in two lines makes code harder to read, not better.
- **Java-style getters and setters.** Use plain attributes, and switch to `@property` only if you later need logic. Callers don't have to change.
- **Deep inheritance trees.** More than two levels is usually a sign to prefer composition: objects that *have* helpers, rather than *are* subclasses of them.
- **Singletons as hidden globals.** They make tests interfere with each other. Create once, pass in.
- **Mutable default arguments.** `def f(items=[])` shares one list across all calls. Use `items=None` and then `if items is None: items = []` inside the function, or `field(default_factory=list)` in dataclasses.
- **Catching every exception.** `except Exception: pass` hides bugs. Catch the specific errors you can actually handle.

---

# Quick Reference

| Pattern | Python tool |
|---|---|
| Factory | `dict` of classes or functions |
| Registry / Plugin | `__init_subclass__` |
| Builder | `@dataclass` with defaults, or a fluent class returning `self` |
| Singleton | module-level object, `@functools.cache` |
| Decorator | `@decorator` + `functools.wraps` |
| Adapter / Facade / Proxy | small wrapper class, `functools.cached_property` |
| Composite | same method on leaf and container, recursion |
| Strategy | pass a function, or `typing.Protocol` |
| Template Method | `abc.ABC` + `@abstractmethod` |
| Observer | `defaultdict(list)` of callbacks |
| Command | object with `execute()`/`undo()`, or `functools.partial` |
| Iterator | generators, `yield`, `itertools` |
| Chain of Responsibility | list of handler functions |
| State | `Enum` + transition table |
| Context Manager | `with`, `@contextlib.contextmanager`, `ExitStack` |
| Dependency Injection | constructor arguments + `Protocol` |
| Single Dispatch | `functools.singledispatch` |
| Null Object | do-nothing class as the default |
| Interface | `abc.ABC` + `@abstractmethod`, or `typing.Protocol` |
| Producer-Consumer | `queue.Queue` + `threading.Thread`, one stop item per consumer |
| Thread Pool | `concurrent.futures.ThreadPoolExecutor` |
| Object Pool | `queue.Queue` of ready objects + `@contextmanager` |

## Further Reading

- [Python Patterns Guide](https://python-patterns.guide/) by Brandon Rhodes: the classic patterns, re-examined for Python
- [`functools` documentation](https://docs.python.org/3/library/functools.html): `cache`, `wraps`, `partial`, `singledispatch`, `cached_property`
- [`contextlib` documentation](https://docs.python.org/3/library/contextlib.html): context manager helpers
- [`typing.Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol): structural typing for duck-typed interfaces
- *Fluent Python* (2nd edition) by Luciano Ramalho: chapters on functions as objects and design patterns with first-class functions
