"""Python's own housekeeping (the search for objects that point at each other in a circle) waits while a design is made. A design is millions of small
tuples, none of them in a circle: the search went through all of them again and again, a third of the whole time, and never found anything."""
import functools
import gc
import threading

_LOCK = threading.Lock()
_DEEP = [0, False]                 # how many are at work, and whether it ran before


class calm:
    def __enter__(self):
        with _LOCK:
            if not _DEEP[0]:
                _DEEP[1] = gc.isenabled()
                gc.disable()
            _DEEP[0] += 1

    def __exit__(self, *_a):
        with _LOCK:
            _DEEP[0] -= 1
            if not _DEEP[0] and _DEEP[1]:
                gc.enable()


def quietly(f):
    """f, without the housekeeping."""
    @functools.wraps(f)
    def g(*a, **k):
        with calm():
            return f(*a, **k)
    return g
