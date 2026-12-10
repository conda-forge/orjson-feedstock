# Regression checks for the vulnerabilities fixed in meteorjson, run through the orjson alias.
# Adapted from the tests in https://github.com/trailofbits/meteorjson (MPL-2.0 / Apache-2.0 / MIT).
# Each check fails on unpatched orjson 3.13.0.
import gc
import json
import subprocess
import sys
import tracemalloc

import orjson


def run_isolated(code):
    # Run in a child process so a crash cannot take down the test runner.
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, (result.returncode, result.stderr)


def test_hash_colliding_keys():
    # meteorjson #57: keys with colliding cache hashes were read back as each other.
    a = bytes.fromhex("e8beac3920044b3e2d41412cf481ad9c6162636465666768696a6b6c6d6e6f70").decode()
    b = bytes.fromhex("e9beac3920044b3e2c41412cf481ad9c6162636465666768696a6b6c6d6e6f70").decode()
    expected = {a: 1, b: 2}
    assert orjson.loads(json.dumps(expected).encode()) == expected
    # Across calls: a key cached by an earlier call must not replace a later one.
    assert orjson.loads(json.dumps({a: 1}).encode()) == {a: 1}
    assert orjson.loads(json.dumps({b: 2}).encode()) == {b: 2}


def test_tuple_recursion_limit():
    # meteorjson #66: nested tuples bypassed the recursion limit.
    value = "x"
    for _ in range(512):
        value = (value,)
    try:
        orjson.dumps(value)
    except orjson.JSONEncodeError as exc:
        assert "Recursion limit reached" in str(exc), str(exc)
    else:
        raise AssertionError("deeply nested tuple serialized")


def test_released_memoryview():
    # meteorjson #67: loads() read from a released memoryview.
    run_isolated(
        """
import mmap
import orjson

mapping = mmap.mmap(-1, mmap.PAGESIZE)
mapping[:3] = b'[1]'
view = memoryview(mapping)[:3]
view.release()
mapping.close()
try:
    orjson.loads(view)
except orjson.JSONDecodeError:
    pass
else:
    raise AssertionError('released memoryview accepted')
"""
    )


def test_uuid_missing_int():
    # meteorjson #71: a UUID without an int attribute crashed dumps().
    run_isolated(
        """
import uuid
import orjson

value = uuid.UUID(int=0)
object.__delattr__(value, 'int')
try:
    orjson.dumps(value)
except orjson.JSONEncodeError:
    pass
else:
    raise AssertionError('invalid UUID serialized')
"""
    )


def test_duplicate_keys_do_not_leak():
    # meteorjson #72: duplicate parsed keys leaked a reference each.
    key = b"q" * 80
    payload = b'{"' + key + b'":1,"' + key + b'":2}'
    for _ in range(100):
        orjson.loads(payload)
    gc.collect()
    tracemalloc.start()
    before = tracemalloc.get_traced_memory()[0]
    for _ in range(5_000):
        orjson.loads(payload)
    gc.collect()
    growth = tracemalloc.get_traced_memory()[0] - before
    tracemalloc.stop()
    assert growth < 50_000, growth
    assert orjson.loads(payload) == {"q" * 80: 2}


if __name__ == "__main__":
    failed = []
    for name, func in list(globals().items()):
        if name.startswith("test_") and callable(func):
            try:
                func()
                print(f"PASS {name}")
            except Exception as exc:
                print(f"FAIL {name}: {exc!r}")
                failed.append(name)
    sys.exit(1 if failed else 0)
