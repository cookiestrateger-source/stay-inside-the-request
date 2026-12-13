"""Generate schema/order.schema.json from the dataclasses in tinycart.models.

Other teams validate their order files against this schema, so it is checked in
and CI fails when it no longer matches the models.

    python scripts/gen_schema.py           # rewrite the schema file
    python scripts/gen_schema.py --check   # exit 1 if the file is out of date
"""

from __future__ import annotations

import dataclasses
import json
import sys
import types
import typing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tinycart.models import Order  # noqa: E402

SCHEMA_PATH = ROOT / "schema" / "order.schema.json"
PRIMITIVES = {str: "string", int: "integer", bool: "boolean", float: "number"}


def type_schema(tp: object) -> dict:
    if tp in PRIMITIVES:
        return {"type": PRIMITIVES[tp]}
    if tp is type(None):
        return {"type": "null"}
    if dataclasses.is_dataclass(tp):
        return object_schema(tp)
    origin = typing.get_origin(tp)
    args = typing.get_args(tp)
    if origin in (tuple, list):
        return {"type": "array", "items": type_schema(args[0])}
    if origin in (typing.Union, types.UnionType):
        return {"anyOf": [type_schema(arg) for arg in args]}
    raise TypeError(f"no schema mapping for {tp!r}")


def object_schema(cls: type) -> dict:
    hints = typing.get_type_hints(cls)
    properties = {}
    required = []
    for field in dataclasses.fields(cls):
        properties[field.name] = type_schema(hints[field.name])
        no_default = (
            field.default is dataclasses.MISSING
            and field.default_factory is dataclasses.MISSING
        )
        if no_default:
            required.append(field.name)
    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


def build() -> str:
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "tinycart order file",
        "type": "array",
        "items": object_schema(Order),
    }
    return json.dumps(schema, indent=2) + "\n"


def main(argv: list[str]) -> int:
    expected = build()
    if "--check" in argv:
        current = (
            SCHEMA_PATH.read_text(encoding="utf-8") if SCHEMA_PATH.exists() else ""
        )
        if current != expected:
            print(
                "schema/order.schema.json is out of date. "
                "Run: python scripts/gen_schema.py",
                file=sys.stderr,
            )
            return 1
        print("schema is up to date")
        return 0
    SCHEMA_PATH.write_text(expected, encoding="utf-8")
    print(f"wrote {SCHEMA_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
