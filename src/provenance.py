import re
import data as D


def fmt(v, dec):
    if v is None:
        return "-"
    return f"{v // 100}.{v % 100:02d}" if dec == 2 else f"{v // 10}.{v % 10}"


def _row(txt, name, vals, dec):
    pats = []
    for v in vals:
        s = fmt(v, dec)
        alts = [re.escape(s)]
        if dec == 2 and s.endswith("0"):
            alts.append(re.escape(s[:-1]))
        pats.append("(?:" + "|".join(alts) + ")")
    rx = re.escape(name).replace(r"\-", "[-\u2010]?") + r"\s+\S+\s+" + r"\s+".join(pats)
    return re.search(rx, txt, re.I) is not None


def check_transcription(txt):
    alias = {"LLaVA-1.5": "LLaVA-1.5-Vicuna", "LLaVA-1.6": "LLaVA-1.6-Vicuna"}
    rows_ok = 0
    total = 0
    for k, v in D.T5.items():
        total += 1
        rows_ok += _row(txt, k, v, 2)
    for k, (v, rep) in D.T6.items():
        total += 1
        rows_ok += _row(txt, alias.get(k, k), v + [rep], 1)
    missing = []
    for arr in (D.T7_A, D.T7_B, [x for _, v in D.T8 for x in v], D.T13["Otter"], D.T13["Mantis-Flamingo"], D.T5_DELTA_REPORTED):
        for v in arr:
            s = fmt(v, 2)
            if re.search(r"(?<![\d.])" + re.escape(s) + r"(?!\d)", txt) is None:
                missing.append(s)
    t1 = []
    for r in D.T1 + D.T1S:
        for key in ("lent", "lenti"):
            if re.search(r"(?<![\d.,])" + str(r[key]) + r"(?![\d.])", txt) is None:
                t1.append((r["name"], key))
        a = fmt(r["avgi"], 1)
        alts = [a, a[:-2]] if a.endswith(".0") else [a]
        if not any(re.search(r"(?<![\d.])" + re.escape(x) + r"(?![\d])", txt) for x in alts):
            t1.append((r["name"], "avgi"))
    return rows_ok, total, missing, t1


def check_pages(txt):
    pages = txt.split("\f")
    bad = []
    for key, cap in D.TABLE_CAPTIONS.items():
        i = D.SOURCE_PAGES[key] - 1
        norm = re.sub(r"\s+", " ", pages[i]) if i < len(pages) else ""
        if cap not in norm:
            bad.append(key)
    return len(D.TABLE_CAPTIONS), bad
