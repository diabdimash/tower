# backend/services/rejected.py
"""Inputs refused field by field: shared by every analysis's inputs, single and bulk."""

from typing import Any, Dict, List


class RejectedInputs(ValueError):
    """Values that can't be inputs; problems says which and why, as a 422 lists them."""

    def __init__(self, problems: List[Dict[str, Any]]):
        super().__init__('; '.join(f"{p['loc'][-1]}: {p['msg']}" for p in problems))
        self.problems = problems
