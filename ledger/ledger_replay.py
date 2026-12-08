import json, os
import ml_ai_ledger as L

WAD = L.WAD_ONE


def apply(led, rec):
    return led.record_transition(
        incoming_registers=rec["regs"], incoming_friction_wad=WAD // 10, friction_point=rec["fp"],
        falsification_probe=rec["probe"], purged_assumptions_additions=rec["purged"],
        extra_register_updates={"claim_type": "interpretability", "evidence_class": "theoretical", "modality": "multimodal",
                                "model_family": "Mantis (audit target)", "benchmark_name": "n/a"})


def load(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(ln) for ln in fh if ln.strip() != ""]


def replay(path):
    led = L.instantiate()
    recs = load(path)
    for r in recs:
        apply(led, r)
    led.verify_chain()
    return led, recs


def cycle_report(led, recs, n):
    prev, cur = led.history[n - 1], led.history[n]
    rec = recs[n - 1]
    keys = ("input_evidence_wad", "friction_loss_wad", "net_output_wad", "epistemic_score_wad", "uncertainty_wad")
    return {
        "cycle": n, "phase": rec["phase"], "prev_hash": cur.prev_hash, "state_hash": cur.state_hash,
        "inputs": {"incoming_registers": rec["regs"], "incoming_friction_wad": WAD // 10, "friction_point": rec["fp"],
                   "falsification_probe": rec["probe"], "purged_additions": rec["purged"]},
        "registers_before": {k: prev.registers[k] for k in keys},
        "registers_after": {k: cur.registers[k] for k in keys},
        "chain_continuity": cur.prev_hash == prev.state_hash,
        "hash_recomputed_matches": L._sha256(L._canonical(prev.state_hash, n, cur.registers)) == cur.state_hash,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    led, recs = replay(os.path.join(here, "csl_log.jsonl"))
    for s in led.history:
        print(s.cycle_count, s.state_hash)
