"""Complete the local consumer lock using the rendered library's actual bytes."""
import hashlib
import json
from pathlib import Path

library = json.loads(Path("rattle.lock").read_text(encoding="utf-8"))
name = library["package"]["name"]
lock = {
    "format": library["format"],
    "package": {"name": "consumer", "version": "0.1.0"},
    "toolchain": {**library["toolchain"], "path": "../../../rattlex/rattlex"},
    "dependencies": [name],
    "packages": {
        name: {
            "source": {"path": "../.."},
            "module_sha256": hashlib.sha256(Path("MODULE.bazel").read_bytes()).hexdigest(),
            "version": library["package"]["version"],
            "dependencies": [],
        }
    },
}
Path("examples/consumer/rattle.lock").write_text(
    json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
