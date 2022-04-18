from contextlib import contextmanager
import sys
from copy import deepcopy


def filledList(n: int, element):
    return list(deepcopy(element) for _ in range(n))


# https://stackoverflow.com/a/14981125
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)


# Based on https://stackoverflow.com/questions/2125702/how-to-suppress-console-output-in-python
@contextmanager
def stdoutToStderr():
    old_stdout = sys.stdout
    sys.stdout = sys.stderr
    try:
        yield
    finally:
        sys.stdout = old_stdout
