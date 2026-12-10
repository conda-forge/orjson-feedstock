# SPDX-License-Identifier: MPL-2.0
# Adapted from meteorjson-orjson:
# https://github.com/trailofbits/meteorjson/tree/v3.13.0/orjson-compat
#
# conda-forge ships orjson as an alias of meteorjson, Trail of Bits' fork of
# orjson with fixes for the vulnerabilities disclosed on 2026-12-10.

import sys

import meteorjson
from meteorjson import meteorjson as _extension

# Keep the native extension reachable as orjson.orjson, as in upstream orjson.
meteorjson.orjson = _extension
sys.modules[f"{__name__}.orjson"] = _extension
sys.modules[__name__] = meteorjson
