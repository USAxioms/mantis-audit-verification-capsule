"""F15 module: identifier-level overlap between a training manifest and test manifests.
Exact integers/Fractions only. No default paths, no defaults for any config key, no silent drops:
unmatched records are counted and must not exceed config['max_unmatched']."""
import hashlib
import json
import re
import sys
from fractions import Fraction as F


class OverlapConfigError(Exception):
    pass


class UnmatchedExceeded(Exception):
    pass


TOP_KEYS = ("train", "test_sets", "id_regex", "lowercase", "max_unmatched")
TRAIN_KEYS = ("path", "format", "field")
SET_KEYS = ("name", "path", "format", "field")
FIRST_N = 20


def _need(d, keys, where):
    for k in keys:
        if k not in d:
            raise OverlapConfigError(f"{where}: missing '{k}'")


def _walk(rec, path):
    cur = rec
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            raise OverlapConfigError(f"field path '{path}' not found")
        cur = cur[key]
    return cur


def read_values(text, fmt, field):
    if fmt == "txt":
        return [ln for ln in text.splitlines() if ln != ""]
    if fmt == "jsonl":
        recs = [json.loads(ln) for ln in text.splitlines() if ln.strip() != ""]
    elif fmt == "json":
        recs = json.loads(text)
        if not isinstance(recs, list):
            raise OverlapConfigError("json manifest must be a list of records")
    else:
        raise OverlapConfigError(f"unknown format '{fmt}'")
    out = []
    for r in recs:
        v = _walk(r, field)
        if isinstance(v, list):
            out.extend(str(x) for x in v)
        else:
            out.append(str(v))
    return out


def extract_ids(values, id_regex, lowercase):
    rx = re.compile(id_regex)
    if "vid" not in rx.groupindex:
        raise OverlapConfigError("id_regex needs a named group 'vid'")
    ids = set()
    unmatched = 0
    for v in values:
        m = rx.search(v)
        if m is None or m.group("vid") in (None, ""):
            unmatched += 1
            continue
        vid = m.group("vid")
        ids.add(vid.lower() if lowercase else vid)
    return ids, unmatched


def compare(train_ids, test_ids):
    if not test_ids:
        raise OverlapConfigError("empty test id set")
    inter = sorted(train_ids & test_ids)
    return {"n_train": len(train_ids), "n_test": len(test_ids), "n_overlap": len(inter),
            "overlap_over_test": F(len(inter), len(test_ids)),
            "overlap_sha256": hashlib.sha256("\n".join(inter).encode("utf-8")).hexdigest(),
            "first_overlaps": inter[:FIRST_N],
            "verdict": "ID_OVERLAP_FOUND" if inter else "NO_ID_OVERLAP"}


def run(config, read_text):
    _need(config, TOP_KEYS, "config")
    _need(config["train"], TRAIN_KEYS, "train")
    tr = config["train"]
    train_ids, unmatched = extract_ids(read_values(read_text(tr["path"]), tr["format"], tr["field"]),
                                       config["id_regex"], config["lowercase"])
    per = {}
    union = set()
    for s in config["test_sets"]:
        _need(s, SET_KEYS, "test_set")
        if s["name"] in per:
            raise OverlapConfigError(f"duplicate test set name '{s['name']}'")
        ids, u = extract_ids(read_values(read_text(s["path"]), s["format"], s["field"]), config["id_regex"], config["lowercase"])
        unmatched += u
        per[s["name"]] = compare(train_ids, ids)
        union |= ids
    if unmatched > config["max_unmatched"]:
        raise UnmatchedExceeded(f"{unmatched} unmatched > {config['max_unmatched']}")
    return {"per_test_set": per, "union": compare(train_ids, union), "unmatched_total": unmatched}


def _canon(x):
    if isinstance(x, F):
        return f"{x.numerator}/{x.denominator}"
    if isinstance(x, dict):
        return {k: _canon(x[k]) for k in sorted(x)}
    if isinstance(x, list):
        return [_canon(i) for i in x]
    return x


def report_json(config, read_text):
    return json.dumps(_canon(run(config, read_text)), indent=2)


def _read_file(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def main(argv, read_text, out):
    out.write(report_json(json.loads(read_text(argv[1])), read_text) + "\n")


if __name__ == "__main__":
    main(sys.argv, _read_file, sys.stdout)
