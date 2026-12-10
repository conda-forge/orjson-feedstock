# Checks that the orjson package is an alias of meteorjson.
import importlib.metadata

import meteorjson
import orjson
import orjson.orjson
from orjson import dumps, loads

assert orjson is meteorjson, orjson
assert orjson.orjson is meteorjson.meteorjson
assert loads is meteorjson.loads and dumps is meteorjson.dumps
assert orjson.JSONDecodeError is meteorjson.JSONDecodeError
assert orjson.__version__ == meteorjson.__version__ == "3.13.0", orjson.__version__
assert importlib.metadata.version("orjson") == "3.13.0"
assert importlib.metadata.requires("orjson") == ["meteorjson==3.13.0"]
assert orjson.loads(orjson.dumps({"a": [1, 2.5, None]})) == {"a": [1, 2.5, None]}
print("orjson is an alias of meteorjson", meteorjson.__version__)
