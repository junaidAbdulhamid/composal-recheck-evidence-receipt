"""Compare synthetic product QA evidence against a declared recheck contract."""
import json
import sys
from pathlib import Path


def unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate key: " + key)
        out[key] = value
    return out


def value(obj, name, typ):
    if type(obj) is not dict or type(obj.get(name)) is not typ:
        raise ValueError("invalid " + name)
    v = obj[name]
    if typ is str and not v.strip():
        raise ValueError("blank " + name)
    return v


def observations(obj, key):
    v = value(obj, key, list)
    if any(type(x) is not str or not x.strip() for x in v):
        raise ValueError("invalid " + key + " entry")
    return v


def receipt(data):
    expected = value(data, "contract", dict)
    keys = ["journey", "revision", "fixture", "role"]
    contract = {key: value(expected, key, str) for key in keys}
    required = observations(expected, "required")
    if not required or len(set(required)) != len(required):
        raise ValueError("required observations must be nonempty and unique")
    rows = []
    ids = set()
    for run in value(data, "runs", list):
        rid = value(run, "id", str)
        if rid in ids:
            raise ValueError("duplicate run id: " + rid)
        ids.add(rid)
        mismatch = [key for key in keys if value(run, key, str) != contract[key]]
        passed = value(run, "passed", bool)
        observed = observations(run, "observed")
        required_set = set(required)
        projected = [step for step in observed if step in required_set]
        reasons = [key + "_mismatch" for key in mismatch]
        if not passed:
            reasons.append("reported_failure")
        if projected != required:
            reasons.append("required_sequence_mismatch")
        rows.append({"id": rid, "status": "HOLD" if reasons else "MATCH",
                     "reasons": reasons, "required_observed": projected})
    matches = sum(row["status"] == "MATCH" for row in rows)
    return {"status": "READY" if rows and matches == len(rows) else "HOLD",
            "matches": matches, "held": len(rows)-matches, "runs": rows}


def main():
    if len(sys.argv) != 2:
        print("usage: python main.py INPUT.json", file=sys.stderr)
        return 2
    try:
        report = receipt(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"),
                                    object_pairs_hook=unique_pairs,
                                    parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s))))
    except (OSError, ValueError, RecursionError) as exc:
        print("invalid input:", exc, file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(report["status"] != "READY")


if __name__ == "__main__":
    sys.exit(main())
