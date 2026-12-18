# Lomu Terminal Music Player

## 📬 Background
- A personal project to build a terminal music player from scratch for fun.

## 🩻 Structure
- As of now, there exists two main directories:
    1. The main project directory
    2. The testing directory (using `pytest`)
- I've split up the main application into three parts:
    1. Library (tracks, metadata, playlists)
    2. Playback (controlling library playback)
    3. UI (terminal UI)

## ⚠️ Disclaimer
- I'm almost completely new to building something like this.
- Things are subject to change as I learn more.

## 📚 Things I've Learned
### 📝 General Things
- General Terms
    - Resourced Managed Player Client (RPMC)
    - Daemon: A process which runs in the background
    - Music Player Daemon (MPD): Server that plays music; clients connect to it
    - Music Player Client (MPC): CLI client for controlling MPD
- Version numbers (x.y.z)
    - x: major (breaking changes like API-breaking code)
    - y: minor (new features which are backwards compatible)
    - z: patch (bug fixes)
    - 0.1.0 is pre-release for features being added
    - 1.0.0 is first v1 stable release
- `__init__.py`
    - Tells Python "this directory is a package"
    - Docstrings and versioning
    - Can also export key classes/functions for easier importing elsewhere
    - Enables `from lomu import Player` over `from lomu.player import Player`
### 🗂️ Types
- `from typing import Optional`
    - Like Optionals in Swift
    - A value can be of a certain type, or `None`
    - `var: Optional[int] = None`
- Named Constants (`Enum`)
    - Implemented in `lomu/library/track.py`
    - Learned how to create safe, type-checked constants
    - To ensure type safety from string values
    - Was used for my file audio types
- Iterable
    - Something you can loop over
    - An object which you can get an iterator from by using `iter(obj)`
    - Example: a list of numbers
- Iterator
    - An object which produces values one at a time, remembers its progress, and is itself iterable
    - `list(nums_list)` "consumes" an iterable, collecting all of its items and leaving the iterator exhausted
    - `[nums_list]` does NOT "consume" an iterable - it just puts it inside of a list where the items are not collected
    - `next(iterator)` advances the iterator and returns the next value
    - Example: `items = [1, 2, 3]  # iterable`
    - Example: `it = iter(items)  # iterator`
### 🗃️ Classes
- Factory Methods
    - Implemented in `lomu/library/metadata.py`
    - This was a design pattern I wasn't even aware of before this project
    - Client, Product, Concrete Implementation, Creator, Factory Method
    - A Client wants a Product from the Creator
    - The Creator executes its Factory Method
    - The Factory Method decides which Concrete Implementation to return
    - An interface asks others to provide a Concrete Implementation
- Dataclasses (Slots & Frozen)
    - Implemented in `lomu/library/track.py`
    - This is basically like a struct - purely for holding data
    - Slots reduce memory footprint by eliminating the dynamic dictionary
    - Frozen for object ummutability (safer to freeze an audio track's data)
- `object.__setattr__()`
    - Allows you to dynamically set attributes of an object
    - Even if that object is frozen
- `abc`, `ABC`, `@abstractmethod`
    - Abstract Base Class is one that cannot be instantiated from
    - `class ClassName(ABC): ...`
    - It can only be inhereted from, because it defines an interface
    - `@abstractmethod` is one that MUST be defined by an implementation class
    - The child class will throw an error if `@abstractmethod` is not defined
- `@classmethod`
    - Turns that method into one that receives the CLASS
    - Instead of the instance
- `@staticmethod`
    - A static method belongs to the class itself, not to any isntance
    - However, it does need an instance or class state
    - A pure utility function that takes input and returns output
- `@property`
    - A method decorator to call the method like an attribute
    - Can use to return immutable or private internal attributes in the body
    - To protect or hide internal data
    - Can also be used to return "computed properties" where the value must be computed in the body each time you call for it
### 🧪 Testing
- Unit/Integration Testing
    - Implemented in `tests/`
    - I learned some basics of unit/integration testing using `pytest`
    - Also learning `pytest` fixtures
    - There was a lot more I could've done with mocking
- `pytest`
    - You don't run the steering wheel, you run the whole car
    - `pytest` is a testing framework
    - Helps automate testing of all features, so you don't need to remember
    - Looks for files that match `test_*.py`
    - Runs all functions `def test_...`
    - Collects assertions and reports which ones failed
- `pytest` Fixtures
    - Reusable setup code
    - Define a function with a `@pytest.fixture` decorator
    - In the function body, define data to return (like `Track` class instance)
    - Tests that need that data will use the function name as an argument
    - Fixture name: `def track(): ...`
    - Pass in fixture: `def test_...(track): ...`
    - `pytest` sees the fixture in the test's args, then calls the fixture
    - The returned data is then available in the test as the fixture's name
    - Does dependancy injection for you
- `assert`
    - Syntax: `assert <any Python statement or code>`
    - If true, nothing happens, if false, raises an `AssertionError`
### 🧾 Logging
- I'm supposed to log where an exception is handled, not where it's raised
- 5 Levels of Logging
    1. `NOTSET` = `0`
    1. `DEBUG` = `10`
    2. `INFO` = `20`
    3. `WARNING` = `30`
    4. `ERROR` = `40`
    5. `CRITICAL` = `50`
- `basicConfig()`
    - Used to format the output of a basic logger
    - Can also use it to configure the logger to write to a `.log` file
- Logging Levels
    - The log level set will only show logs at that level or above
    - Log level of `WARNING` will not show `DEBUG` or `INFO` logs
- Stack Traces
    - Provide `exec_info=True` in a logging argument to output the stack trace
    - Or you can just use `exception()` instead
- Handlers
    - Can configure custom loggers to send to different locations by using handlers
    - Create a base logger via `logging.getLogger(__name__)`
    - The logging level of the base logger will be the default for its handlers
    - Create a handler for console output or file writing
    - Can specify custom logging levels for each handler
    - Then add the handler to the already-created base logger
    - You'll log with the base logger, and it'll hand off messages to its attached handlers
### 🧶 Threading
- Concurrency
    - Altering/swapping CPU core access between many different processes at incredibly high speeds
    - Gives the illusion of parallel processing
- Program, Process, Threads
    - Program: The code I wrote
    - Process: One running instance of the code, owned by the OS, with its own memory
    - Threads: Live instead a process and share its memory
- Process
    - Each process has its own ID, program counter, register set, an address space, open files, I/O devices, etc.
    - The program counter doesn't allow the process control block - the structre the OS uses to reperesent processes - to keep track of more than one task at a time
- Thread
    - An independent path of execution inside one process
    - Each inner executable path of a process (thread) gets assigned its own program counter to run concurrently within the process
    - Each thread gets its own stack, but that stack is from the shared address space of the process it belongs to - so shared data is a concern
    - A thread is not a function
    - Threads inform the OS that specific parts of a program can be executed concurrently
- Multi-Processing vs. Multi-Threading
    - Processes are independent instances of executing code and do not share memory or mostly anything else
    - Threads create multiple independent paths of execution within a single process, sharing that process's memory
    - Spawning new processes can be expensive, taxing on system memory, and may need inter-process communication (IPC)
    - Spawning new threads is inexpensive and is more efficient with memory usage
- Daemon
    - A process that runs in the background
- Python Non-Daemonic Thread (Default)
    - A program will wait for non-daemon threads to complete before it exits
    - `thread = threading.Thread(target=thread_function, args=(1,))`
- Python Daemon Thread
    - A daemon thread will shut down immediately when the program exits
    - The program does not wait for a dameon thread to complete
    - `thread = threading.Thread(target=thread_function, args=(1,), daemon=True)`
- `threading._shutdown()`
    - Python `threading` library waits for every running thread that doesn’t have the daemon flag set to finish
- `thread.join()`
    - To tell one thread to "wait here" for another thread to finish
    - Like telling the main thread to wait until the `thread` thread has finished to proceed with the rest of its own execution
    - The statement will wait until either kind of thread (daemon or not) is finished
- `thread.start()` and `thread.run()`
    - `start()` will create and start a new thread
    - `run()` will execute the thread's work in the current thread which called it
    - By default, `start()` will create a new thread and then call `run()` to run its work in the new thread
    - Calling `run()` on a thread while in the main thread will just execute that thread's work in main (essentially no multi-threading)
- `executor.map()`
    - `map()` submits work to a defined thread pool and returns an iterator that can be used to retrieve the results
    - Results come back in input order
    - Exceptions raise when the iteration reaches that item, and the loop ends there
    - Why: One function, independent inputs, you want results in order, and one failure can abort the whole thing
- `executor.submit()`
    - `submit()` immediately returns a `Future` - a receipt for work that’s pending, running, or done
    - A `Future` has useful methods: `result()`, `exception()`, `done()`, `cancel()`, `add_done_callback()`
    - `as_completed()` takes Futures and yields each one in the order they finish
    - Why: Different functions or arguments, per-task error handling, results as they finish, or Future features like callbacks
- Race Condition
    - A flaw in concurrent code
    - Where the outcome depends on the relative timing or interleaving of multiple threads or processes that access shared state, when at least one of them writes to it
    - Like multiple threads writing to the value of a credit card balance or something
- Locking
    - Only one thread at a time can have the Lock (`threading.Lock()`)
    - Any other thread that wants the Lock must wait until the owner of the Lock gives it up
    - Done via `acquire()` and `release()`, or as a context manager using `with`
    - Prefer `with` over manual `acquire()` and `release()` due to exceptions
    - If an exception fires between them, `release()` is skipped and every other thread waits forever
    - `with` is safer as it releases no matter how the block exits
    - Think of a public restroom with a physical key
    - A lock doesn't prevent other threads from existing or running. It prevents other threads from entering a particular protected section of code while the lock is held.
- Deadlock
    - An implementation bug where a Lock is not released properly
    - Occurs when two or more threads are permanently waiting for something that can only happen if another waiting thread makes progress
    - The same thread cannot re-acquire the same lock as this also results in a deadlock
- RLock
    - Re-entrant lock lets the same thread acquire repeatedly, as long as it releases the same number of times
    - An RLock can only be released by its owner
    - RLock is useful when one locked function calls another that also locks
    - Other threads stay blocked until the owning thread releases the lock as many times as it acquired it
- Semaphore
    - A counter of permits, limiting how many threads can use a resource at once
    - `threading.Semaphore(n)` starts with `n` permits, automatically acquiring and releasing threads
    - `acquire()` takes one of the available permits to do some work (-1)
    - `release()` returns one of the permits and makes it available again (+1)
    - `Lock` is a semaphore with 1 permit
- Barrier
    - Blocks each thread until a certain number of threads reach the barrier
    - Once the threads reach the barrier, then they're released simultaneously
    - `Barrier(3)` blocks each thread that reaches `wait()` until 3 threads are waiting, then they're released
    - `Barrier(3)` is reusable: it'll reset after 3 threads have called `wait()`, then be up again for any next 3 threads
    - `wait(timeout=5)` makes the barrier give up waiting for `n` threads after 5 seconds, and any thread who was waiting there gets `threading.BrokenBarrierError`
