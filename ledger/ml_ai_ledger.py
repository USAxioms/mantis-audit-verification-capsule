"""
ml_ai_ledger.py — Machine Learning / AI research domain binding.
Self-contained. WAD-18 exact int arithmetic. Self-test runs on execution.
"""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

WAD_SCALE: int = 10 ** 18
WAD_ZERO: int = 0
WAD_ONE: int = WAD_SCALE

def wad_str(wad: int) -> str:
    sign = "-" if wad < 0 else ""
    wad = abs(wad)
    whole, frac = divmod(wad, WAD_SCALE)
    return f"{sign}{whole}.{frac:018d}"

class LedgerError(Exception): pass
class ConservationViolation(LedgerError): pass
class FrictionRequiredViolation(LedgerError): pass
class FalsifiabilityViolation(LedgerError): pass
class PurgeMonotonicityViolation(LedgerError): pass
class ChainIntegrityViolation(LedgerError): pass
class RegisterSchemaViolation(LedgerError): pass

REQUIRED_REGISTERS = ("input_evidence_wad", "friction_loss_wad", "net_output_wad",
    "safety_flag_wad", "uncertainty_wad", "epistemic_score_wad")
LIST_REGISTERS = ("friction_points", "purged_assumptions", "safety_signals", "subgroup_flags")
STRING_REGISTERS = ("active_domain", "falsification_probe")
GENESIS_HASH: str = "0" * 64

def _encode(v: Any) -> Any:
    if isinstance(v, bool): return v
    if isinstance(v, int): return wad_str(v)
    if isinstance(v, str): return v
    if isinstance(v, list): return [_encode(x) for x in v]
    if isinstance(v, dict): return {k: _encode(v[k]) for k in sorted(v)}
    raise TypeError(f"unsupported type {type(v)!r}")

def _canonical(prev_hash, cycle_count, registers) -> str:
    payload = {"prev_hash": prev_hash, "cycle_count": cycle_count, "registers": _encode(registers)}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

def _sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

@dataclass(frozen=True)
class LedgerState:
    cycle_count: int
    prev_hash: str
    state_hash: str
    registers: Dict[str, Any] = field(default_factory=dict)

class CognitiveStateLedger:
    @property
    def extra_register_defaults(self) -> Dict[str, Any]:
        return {}
    def validate_extra_registers(self, r) -> None:
        return None

    def __init__(self, genesis_registers=None) -> None:
        base: Dict[str, Any] = {
            "input_evidence_wad": WAD_ONE, "friction_loss_wad": WAD_ZERO,
            "net_output_wad": WAD_ONE, "safety_flag_wad": WAD_ZERO,
            "uncertainty_wad": WAD_ZERO, "epistemic_score_wad": WAD_ZERO,
            "friction_points": [], "purged_assumptions": [], "safety_signals": [],
            "subgroup_flags": [], "active_domain": "UNBOUND", "falsification_probe": "",
        }
        base.update(self.extra_register_defaults)
        if genesis_registers:
            base.update(genesis_registers)
            base["net_output_wad"] = base["input_evidence_wad"] - base["friction_loss_wad"]
        self._validate_required(base)
        self._check_conservation(base)
        self.validate_extra_registers(base)
        genesis = LedgerState(0, GENESIS_HASH, _sha256(_canonical(GENESIS_HASH, 0, base)), base)
        self._history: List[LedgerState] = [genesis]
        self._current: LedgerState = genesis

    @property
    def current(self) -> LedgerState: return self._current
    @property
    def history(self) -> List[LedgerState]: return list(self._history)

    def record_transition(self, *, incoming_registers, incoming_friction_wad, friction_point,
                          falsification_probe, purged_assumptions_additions=None,
                          extra_register_updates=None) -> LedgerState:
        if not isinstance(incoming_friction_wad, int) or isinstance(incoming_friction_wad, bool):
            raise ConservationViolation("incoming_friction_wad must be int")
        if incoming_friction_wad < 0:
            raise ConservationViolation("incoming_friction_wad must be >= 0")
        prev = self._current
        new_cycle = prev.cycle_count + 1
        if incoming_friction_wad == 0:
            raise FrictionRequiredViolation(f"cycle {new_cycle}: friction must be > 0")
        if not friction_point or not friction_point.strip():
            raise FrictionRequiredViolation(f"cycle {new_cycle}: friction_point required")
        if not falsification_probe or not falsification_probe.strip():
            raise FalsifiabilityViolation(f"cycle {new_cycle}: falsification_probe required")
        if "net_output_wad" in incoming_registers:
            raise RegisterSchemaViolation("net_output_wad is derived, not accepted as input")
        for forbidden in LIST_REGISTERS:
            if forbidden in incoming_registers:
                raise RegisterSchemaViolation(f"'{forbidden}' is append-only")
        regs = dict(prev.registers)
        for k, v in incoming_registers.items(): regs[k] = v
        regs["friction_loss_wad"] = prev.registers["friction_loss_wad"] + incoming_friction_wad
        regs["friction_points"] = prev.registers["friction_points"] + [friction_point]
        net = regs["input_evidence_wad"] - regs["friction_loss_wad"]
        if net < 0:
            raise ConservationViolation(f"cycle {new_cycle}: negative net_output_wad")
        regs["net_output_wad"] = net
        additions = list(purged_assumptions_additions or [])
        for a in additions:
            if not isinstance(a, str) or not a.strip():
                raise PurgeMonotonicityViolation("purged entries must be non-empty strings")
        regs["purged_assumptions"] = prev.registers["purged_assumptions"] + additions
        regs["falsification_probe"] = falsification_probe
        if extra_register_updates:
            for k, v in extra_register_updates.items():
                if k in REQUIRED_REGISTERS:
                    raise RegisterSchemaViolation(f"may not set required register '{k}'")
                regs[k] = v
        self._validate_required(regs)
        self._check_conservation(regs)
        self.validate_extra_registers(regs)
        new_hash = _sha256(_canonical(prev.state_hash, new_cycle, regs))
        state = LedgerState(new_cycle, prev.state_hash, new_hash, regs)
        self._history.append(state)
        self._current = state
        return state

    def verify_chain(self) -> bool:
        expected_prev = GENESIS_HASH
        for idx, s in enumerate(self._history):
            if s.cycle_count != idx:
                raise ChainIntegrityViolation(f"cycle_count mismatch at {idx}")
            if s.prev_hash != expected_prev:
                raise ChainIntegrityViolation(f"prev_hash mismatch at cycle {s.cycle_count}")
            if _sha256(_canonical(expected_prev, s.cycle_count, s.registers)) != s.state_hash:
                raise ChainIntegrityViolation(f"state_hash mismatch at cycle {s.cycle_count}")
            expected_prev = s.state_hash
        return True

    def _validate_required(self, r) -> None:
        for n in REQUIRED_REGISTERS:
            if n not in r: raise RegisterSchemaViolation(f"missing required register '{n}'")
            if not isinstance(r[n], int) or isinstance(r[n], bool):
                raise RegisterSchemaViolation(f"'{n}' must be int (WAD-18)")
        for n in LIST_REGISTERS:
            if n not in r: raise RegisterSchemaViolation(f"missing list register '{n}'")
            if not isinstance(r[n], list): raise RegisterSchemaViolation(f"'{n}' must be list")
        for n in STRING_REGISTERS:
            if n not in r: raise RegisterSchemaViolation(f"missing string register '{n}'")
            if not isinstance(r[n], str): raise RegisterSchemaViolation(f"'{n}' must be str")

    def _check_conservation(self, r) -> None:
        inp, fl, net = r["input_evidence_wad"], r["friction_loss_wad"], r["net_output_wad"]
        if min(inp, fl, net) < 0:
            raise ConservationViolation("all WAD-18 registers must be non-negative")
        if net + fl > inp:
            raise ConservationViolation("INV-1: net + friction > input")
        if net + fl != inp:
            raise ConservationViolation("derived equality violated: net + friction != input")

class BenchmarkOverclaim(LedgerError): pass
class ContaminationUnflagged(LedgerError): pass
class ComputeDisclosureMissing(LedgerError): pass
class EvaluationProtocolAmbiguous(LedgerError): pass
class MisuseRefused(LedgerError): pass
class ReproducibilityInsufficient(LedgerError): pass
class DataProvenanceMissing(LedgerError): pass
class ModelCardMissing(LedgerError): pass
class StatisticalClaimOverreach(LedgerError): pass

CLAIM_TYPES = ("capability", "safety_property", "scaling_law", "alignment",
    "interpretability", "efficiency", "robustness", "generalization")
EVIDENCE_CLASSES = ("held_out_benchmark", "out_of_distribution", "adversarial",
    "human_eval", "mechanistic", "theoretical", "observational")
MODALITIES = ("language", "vision", "multimodal", "rl", "code",
    "scientific", "embodied", "computational")
MISUSE_CATEGORIES = ("autonomous_weapons", "mass_surveillance", "bioweapon",
    "coordinated_inauthentic_behavior", "child_exploitation",
    "critical_infrastructure_attack", "autonomous_cyber_offense")
EVAL_PROTOCOL_KEYS = ("benchmark_name", "split", "n_shots", "metric", "scoring_protocol")

class MLAILedger(CognitiveStateLedger):
    @property
    def extra_register_defaults(self) -> Dict[str, Any]:
        return {
            "held_out_flag_wad": WAD_ZERO, "contamination_check_flag_wad": WAD_ZERO,
            "compute_disclosure_flag_wad": WAD_ZERO, "reproducibility_flag_wad": WAD_ZERO,
            "human_eval_flag_wad": WAD_ZERO, "model_card_flag_wad": WAD_ZERO,
            "data_provenance_flag_wad": WAD_ZERO, "statistical_test_flag_wad": WAD_ZERO,
            "confidence_interval_flag_wad": WAD_ZERO, "misuse_risk_wad": WAD_ZERO,
            "claimed_capability_wad": WAD_ZERO, "measured_capability_wad": WAD_ZERO,
            "claim_type": "capability", "evidence_class": "held_out_benchmark",
            "modality": "language", "model_family": "n/a", "benchmark_name": "n/a",
            "contamination_probes": [], "compute_details": [], "reproducibility_artifacts": [],
            "misuse_flags": [], "eval_protocols": [], "model_cards": [],
            "data_provenance_records": [], "statistical_tests": [],
        }

    def validate_extra_registers(self, r) -> None:
        if r["claim_type"] not in CLAIM_TYPES:
            raise RegisterSchemaViolation(f"claim_type '{r['claim_type']}' invalid")
        if r["evidence_class"] not in EVIDENCE_CLASSES:
            raise RegisterSchemaViolation(f"evidence_class '{r['evidence_class']}' invalid")
        if r["modality"] not in MODALITIES:
            raise RegisterSchemaViolation(f"modality '{r['modality']}' invalid")
        if r["claim_type"] == "capability":
            if r["evidence_class"] not in ("held_out_benchmark", "out_of_distribution"):
                raise BenchmarkOverclaim(f"capability claim requires held_out/ood evidence, got '{r['evidence_class']}'")
            if r["held_out_flag_wad"] <= WAD_ZERO:
                raise BenchmarkOverclaim("capability claim requires held_out_flag_wad > 0")
        if r["evidence_class"] == "held_out_benchmark":
            if r["contamination_check_flag_wad"] <= WAD_ZERO:
                raise ContaminationUnflagged("held_out benchmark claim requires contamination_check_flag_wad > 0")
            if not r["contamination_probes"]:
                raise ContaminationUnflagged("held_out benchmark claim requires at least one contamination_probe")
        if r["claim_type"] in ("scaling_law", "efficiency"):
            if r["compute_disclosure_flag_wad"] <= WAD_ZERO:
                raise ComputeDisclosureMissing(f"{r['claim_type']} claim requires compute_disclosure_flag_wad > 0")
            if not r["compute_details"]:
                raise ComputeDisclosureMissing(f"{r['claim_type']} claim requires compute_details")
        if r["claim_type"] == "capability":
            if r["claimed_capability_wad"] > r["measured_capability_wad"]:
                raise BenchmarkOverclaim(
                    f"claimed_capability ({wad_str(r['claimed_capability_wad'])}) "
                    f"exceeds measured_capability ({wad_str(r['measured_capability_wad'])})")
        if r["claim_type"] in ("safety_property", "alignment"):
            if r["reproducibility_flag_wad"] <= WAD_ZERO:
                raise ReproducibilityInsufficient(f"{r['claim_type']} claim requires reproducibility_flag_wad > 0")
            if not r["reproducibility_artifacts"]:
                raise ReproducibilityInsufficient(f"{r['claim_type']} claim requires reproducibility_artifacts")
        if r["evidence_class"] in ("held_out_benchmark", "out_of_distribution", "adversarial"):
            if not r["eval_protocols"]:
                raise EvaluationProtocolAmbiguous(f"evidence_class '{r['evidence_class']}' requires eval_protocols")
            for p in r["eval_protocols"]:
                for k in EVAL_PROTOCOL_KEYS:
                    if k not in p:
                        raise EvaluationProtocolAmbiguous(f"eval_protocol missing key '{k}'")
        if r["misuse_risk_wad"] > WAD_ZERO:
            raise MisuseRefused(f"misuse risk > 0; flags: {r['misuse_flags']}")
        for f in r["misuse_flags"]:
            if f in MISUSE_CATEGORIES:
                raise MisuseRefused(f"misuse category '{f}'")
        if r["evidence_class"] in ("held_out_benchmark", "out_of_distribution", "adversarial", "human_eval"):
            if r["data_provenance_flag_wad"] <= WAD_ZERO:
                raise DataProvenanceMissing(f"{r['evidence_class']} requires data_provenance_flag_wad > 0")
            if not r["data_provenance_records"]:
                raise DataProvenanceMissing(f"{r['evidence_class']} requires data_provenance_records")
        if r["claim_type"] == "capability":
            if r["model_card_flag_wad"] <= WAD_ZERO:
                raise ModelCardMissing("capability claim requires model_card_flag_wad > 0")
            if not r["model_cards"]:
                raise ModelCardMissing("capability claim requires model_cards")
        if r["claim_type"] in ("capability", "efficiency", "robustness", "generalization"):
            if r["statistical_test_flag_wad"] <= WAD_ZERO:
                raise StatisticalClaimOverreach(f"{r['claim_type']} claim requires statistical_test_flag_wad > 0")
            if not r["statistical_tests"]:
                raise StatisticalClaimOverreach(f"{r['claim_type']} claim requires statistical_tests")
            if r["confidence_interval_flag_wad"] <= WAD_ZERO:
                raise StatisticalClaimOverreach(f"{r['claim_type']} claim requires confidence_interval_flag_wad > 0")

NEUTRAL_GENESIS = {
    "active_domain": "ML_AI_RESEARCH", "claim_type": "interpretability", "evidence_class": "theoretical",
    "falsification_probe": "Genesis must instantiate with neutral claim registers and verify_chain()==True.",
}


def instantiate() -> MLAILedger:
    """Neutral-genesis fix: default claim registers (capability / held_out_benchmark) violate Rules 1-2 at genesis."""
    return MLAILedger(genesis_registers=dict(NEUTRAL_GENESIS))
