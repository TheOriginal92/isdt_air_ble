"""Three-way merge for the JSON files git cannot merge line by line.

The fork only adds translation keys and its own version. Usage, while a
merge is in progress: merge_json.py FILE...
Takes the upstream file and adds what the fork added or changed since the
merge base. Exits with 1 if both sides changed the same value differently
(except the manifest version, where upstream wins).
"""

import json
import subprocess
import sys

MISSING = object()


def merge(base, ours, theirs, path=()):
    if ours == theirs or ours == base:
        return theirs
    if theirs == base:
        return ours
    if isinstance(ours, dict) and isinstance(theirs, dict):
        base = base if isinstance(base, dict) else {}
        merged = {}
        for key in [*theirs, *(k for k in ours if k not in theirs)]:
            value = merge(
                base.get(key, MISSING),
                ours.get(key, MISSING),
                theirs.get(key, MISSING),
                (*path, key),
            )
            if value is not MISSING:
                merged[key] = value
        return merged
    if path == ("version",):
        return theirs
    sys.exit(f"conflict at {'.'.join(path)}")


def stage(number, name):
    return json.loads(subprocess.check_output(["git", "show", f":{number}:{name}"]))


for name in sys.argv[1:]:
    result = merge(stage(1, name), stage(2, name), stage(3, name))
    with open(name, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2, ensure_ascii=False)
        file.write("\n")
