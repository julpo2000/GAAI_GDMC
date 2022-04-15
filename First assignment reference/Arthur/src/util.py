import sys
from typing import List
from copy import deepcopy


def isSequence(sequence):
    """**Determine whether sequence is a sequence**."""
    try:
        sequence[0:-1]
        return True
    except TypeError:
        return False


def filled_list(n: int, element):
    return list(deepcopy(element) for _ in range(n))


def rotate_2d_list(l: List[List]):
    # This is some sorcery
    return list(zip(*reversed(l)))


def eprint(*args, **kwargs):
    """ https://stackoverflow.com/a/14981125 """
    print(*args, file=sys.stderr, **kwargs)
