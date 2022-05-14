from contextlib import contextmanager
import sys
from copy import deepcopy
import numpy as np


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


# Based on https://stackoverflow.com/a/21032099
def normalized(a, order=2, axis=-1):
    norm = np.atleast_1d(np.linalg.norm(a, order, axis))
    norm[norm==0] = 1
    return a / np.expand_dims(norm, axis)
