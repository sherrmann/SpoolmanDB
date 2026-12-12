"""Check that pull requests can update a catalog that has older lint errors."""
import json
import tempfile
from pathlib import Path

from lint_filaments import SCHEMA, allowed_keys, lint_file


def main():
    keys = allowed_keys(json.loads(SCHEMA.read_text(encoding="utf-8")))
    legacy = {
        "name": "PLA {color_name}", "material": "PLA", "density": 1.24,
        "weights": [{"weight": 1000, "spool_weight": 180}], "diameters": [1.75],
        "colors": [{"name": "Blue", "hex": "112233"}],
    }
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        base = root / "base"
        base.mkdir()
        prior = base / "example.json"
        current = root / "example.json"

        def write(path, entries):
            path.write_text(json.dumps({"manufacturer": "Example", "filaments": entries}), encoding="utf-8")

        write(prior, [legacy])
        write(current, [legacy])
        assert lint_file(current, keys).errors
        assert not lint_file(current, keys, base).errors

        new = {**legacy, "colors": [{"name": "Green", "hex": "224433"}]}
        write(current, [legacy, new])
        assert lint_file(current, keys, base).errors
        new["name"] = "{color_name}"
        write(current, [legacy, new])
        assert not lint_file(current, keys, base).errors

        prior.unlink()
        assert lint_file(current, keys, base).errors
    print("ok")


if __name__ == "__main__":
    main()
