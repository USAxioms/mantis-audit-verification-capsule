"""Unit tests on SYNTHETIC fixtures. They verify the module's logic only; they are not data about MVBench or Mantis-Instruct."""
import hashlib
import io
import json

FILES = {
    "train.txt": "A1_0.jpg\nA1_1.jpg\n\nB2_0.jpg\nC3_0.jpg\n",
    "test1.jsonl": '{"meta": {"video": "B2.mp4"}}\n\n{"meta": {"video": "C3.mp4"}}\n{"meta": {"video": "D4.mp4"}}\n{"meta": {"video": "E5.mp4"}}\n',
    "test2.json": '[{"frames": ["A1_0.jpg", "A1_1.jpg"]}, {"frames": ["Z9_0.jpg"]}, {"frames": ["Y8_0.jpg"]}]',
    "disjoint.txt": "D4.mp4\n",
    "lc_train.txt": "b2_0.jpg\n",
    "lc_test.txt": "B2.mp4\n",
    "bad_train.txt": "A1_0.jpg\ngarbage.jpg\n",
    "many.txt": "".join(f"I{n:02d}\n" for n in range(25)),
    "notlist.json": '{"a": 1}',
}
RX = "(?P<vid>[A-Z][0-9])"


def rd(p):
    return FILES[p]


def cfg(**kw):
    c = {"train": {"path": "train.txt", "format": "txt", "field": "-"},
         "test_sets": [{"name": "t1", "path": "test1.jsonl", "format": "jsonl", "field": "meta.video"},
                       {"name": "t2", "path": "test2.json", "format": "json", "field": "frames"}],
         "id_regex": RX, "lowercase": False, "max_unmatched": 0}
    c.update(kw)
    return c


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    return False


def run_tests(O):
    out = O.run(cfg(), rd)
    t1, t2, un = out["per_test_set"]["t1"], out["per_test_set"]["t2"], out["union"]
    assert t1["n_train"] == 3 and t1["n_test"] == 4 and t1["n_overlap"] == 2 and t1["verdict"] == "ID_OVERLAP_FOUND"
    assert str(t1["overlap_over_test"]) == "1/2" and t1["first_overlaps"] == ["B2", "C3"]
    assert t1["overlap_sha256"] == hashlib.sha256(b"B2\nC3").hexdigest()
    assert t2["n_test"] == 3 and t2["n_overlap"] == 1 and str(t2["overlap_over_test"]) == "1/3"
    assert un["n_test"] == 7 and un["n_overlap"] == 3 and str(un["overlap_over_test"]) == "3/7"
    assert un["overlap_sha256"] == hashlib.sha256(b"A1\nB2\nC3").hexdigest() and out["unmatched_total"] == 0
    js = json.loads(O.report_json(cfg(), rd))
    assert O.report_json(cfg(), rd) == json.dumps(js, sort_keys=True, indent=2)
    FILES["cfg.json"] = json.dumps(cfg())
    buf = io.StringIO()
    O.main(["prog", "cfg.json"], rd, buf)
    assert buf.getvalue() == O.report_json(cfg(), rd) + "\n"
    assert js["union"]["overlap_over_test"] == "3/7" and js["per_test_set"]["t1"]["n_overlap"] == 2
    assert O.report_json(cfg(), rd) == O.report_json(cfg(), rd)
    dj = O.run(cfg(test_sets=[{"name": "d", "path": "disjoint.txt", "format": "txt", "field": "-"}]), rd)["union"]
    assert dj["verdict"] == "NO_ID_OVERLAP" and dj["n_overlap"] == 0 and dj["overlap_sha256"] == hashlib.sha256(b"").hexdigest()
    lc = {"train": {"path": "lc_train.txt", "format": "txt", "field": "-"},
          "test_sets": [{"name": "l", "path": "lc_test.txt", "format": "txt", "field": "-"}], "id_regex": "(?P<vid>[A-Za-z][0-9])"}
    assert O.run(cfg(lowercase=False, **lc), rd)["union"]["n_overlap"] == 0
    assert O.run(cfg(lowercase=True, **lc), rd)["union"]["n_overlap"] == 1
    bad = {"train": {"path": "bad_train.txt", "format": "txt", "field": "-"}}
    assert O.run(cfg(max_unmatched=1, **bad), rd)["unmatched_total"] == 1
    assert raises(O.UnmatchedExceeded, lambda: O.run(cfg(max_unmatched=0, **bad), rd))
    mn = {"train": {"path": "many.txt", "format": "txt", "field": "-"},
          "test_sets": [{"name": "m", "path": "many.txt", "format": "txt", "field": "-"}], "id_regex": "(?P<vid>I[0-9]+)"}
    m = O.run(cfg(**mn), rd)["union"]
    assert m["n_overlap"] == 25 and len(m["first_overlaps"]) == 20 and m["first_overlaps"][0] == "I00" and m["first_overlaps"][19] == "I19"
    assert O.extract_ids(["x_"], "(?P<vid>[A-Z]?)_", False) == (set(), 1)
    assert O.extract_ids(["a1", "A1", "b2"], "(?P<vid>[A-Za-z][0-9])", True) == ({"a1", "b2"}, 0)
    assert O.read_values("a\n\nb\n", "txt", "-") == ["a", "b"]
    assert O.read_values('{"x": 1}\n  \n{"x": 2}', "jsonl", "x") == ["1", "2"]
    assert raises(O.OverlapConfigError, lambda: O.extract_ids(["A1"], "[A-Z][0-9]", False))
    assert raises(O.OverlapConfigError, lambda: O.run({"train": {}}, rd))
    assert raises(O.OverlapConfigError, lambda: O.run(cfg(train={"path": "train.txt", "format": "txt"}), rd))
    assert raises(O.OverlapConfigError, lambda: O.run(cfg(test_sets=[{"name": "t", "path": "x", "format": "txt"}]), rd))
    assert raises(O.OverlapConfigError, lambda: O.read_values("x", "csv", "f"))
    assert raises(O.OverlapConfigError, lambda: O.read_values(FILES["notlist.json"], "json", "f"))
    assert raises(O.OverlapConfigError, lambda: O.read_values('{"a": 1}', "jsonl", "a.b"))
    assert raises(O.OverlapConfigError, lambda: O.read_values('{"a": 1}', "jsonl", "zz"))
    dup = [{"name": "t", "path": "disjoint.txt", "format": "txt", "field": "-"}] * 2
    assert raises(O.OverlapConfigError, lambda: O.run(cfg(test_sets=dup), rd))
    assert raises(O.OverlapConfigError, lambda: O.compare({"a"}, set()))
    assert raises(O.OverlapConfigError, lambda: O.run(cfg(test_sets=[]), rd))
    assert O.compare({"a"}, {"a"})["overlap_over_test"] == 1 and O.compare({"a", "b"}, {"c"})["n_train"] == 2
