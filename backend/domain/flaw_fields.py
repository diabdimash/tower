# backend/domain/flaw_fields.py
"""
Which of a flaw's inputs apply, given its weld type, crack location and
environment (M8), as v1's input screen decides them
(app/screens/fatigue/shared/ui_rules.py compute_ui_state; a test keeps the
two equal on every combination). An input that doesn't apply keeps its value
and is shown as not applying, with why; the engine doesn't read it.

v1's screen also said Pm0 is fixed at 444 MPa. In v2 it comes from the
design yield input (CONTEXT.md), so that note is not carried over.
"""

from typing import Dict, Optional

from pydantic import BaseModel, ConfigDict

from backend.domain.fatigue_assessment import FlawInputs

PIPE_PIPE = {'pp_yield_mpa', 'pp_ultimate_mpa', 'pp_elastic_modulus_mpa', 'pp_poisson_ratio', 'pp_ctod_mm',
             'scf_pp_ktm', 'scf_pp_ktb', 'scf_pp_ksr', 'ref_membrane_ratio_pp'}
PIPE_FLANGE = {'pf_yield_mpa', 'pf_ultimate_mpa', 'pf_elastic_modulus_mpa', 'pf_poisson_ratio', 'pf_ctod_mm',
               'scf_pf_ktm', 'scf_pf_ktb', 'scf_pf_ksr', 'ref_membrane_ratio_pf'}
EMBEDDED = {'EMB', 'EPL'}           # embedded in a cylinder or a plate: the crack has an embedment depth p
MK_CALCULATED = {'EXT', 'INT'}      # surface cracks in a cylinder: Mk from the weld geometry; 1.0 for the rest


class FieldRule(BaseModel):
    model_config = ConfigDict(frozen=True)

    applies: bool
    required: bool = False             # must be given (for an embedded crack, p; in seawater, the protection)
    why: Optional[str] = None          # when it doesn't apply


def field_rules(inputs: FlawInputs) -> Dict[str, FieldRule]:
    """The inputs whose use depends on others, each with whether it applies now; the rest always apply."""
    rules: Dict[str, FieldRule] = {}
    pipe_pipe = inputs.weld_type == 'B'
    for name in PIPE_PIPE:
        rules[name] = FieldRule(applies=True) if pipe_pipe else FieldRule(
            applies=False, why=f'A type {inputs.weld_type} weld is pipe to flange: its pipe-flange values are used')
    for name in PIPE_FLANGE:
        rules[name] = FieldRule(applies=True) if not pipe_pipe else FieldRule(
            applies=False, why='A type B weld is pipe to pipe: its pipe-pipe values are used')
    rules['embedment_p_mm'] = FieldRule(applies=True, required=True) if inputs.crack_location in EMBEDDED else \
        FieldRule(applies=False, why='Only an embedded crack has an embedment depth')
    rules['weld_attachment_length_mm'] = FieldRule(applies=True) if inputs.crack_location in MK_CALCULATED else \
        FieldRule(applies=False, why='Mk is 1.0 for this crack location, so the weld geometry is not used')
    rules['cathodic_protection'] = FieldRule(applies=True, required=True) if inputs.environment == 'MARINE' else \
        FieldRule(applies=False, why='Cathodic protection applies only in seawater (Marine)')
    return rules
