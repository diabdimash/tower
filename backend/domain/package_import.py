# backend/domain/package_import.py
"""Importing a package (M7, ADR 0009): what was asked for, and how the run is getting on."""

from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict


BatchChoice = Literal['keep_order', 'package_order', 'as_package']


class ImportOrder(BaseModel):
    """
    copy: new scans and a new batch, unrelated to anything here.
    merge: into the scans here by their ids (ADR 0009) - only what's missing is
    added; where both sides changed, the choices below say what happens.
    """
    model_config = ConfigDict(frozen=True, extra='forbid')

    mode: Literal['copy', 'merge']
    # merge: the scans (package ids) whose inputs become the package's where they differ; None: every one
    inputs_from_package: Optional[List[str]] = None
    # merge: scans whose readings changed on both sides that take the package's as current (else this machine's)
    current_from_package: List[str] = []
    # merge, the batch here already: add its missing scans keeping this order, taking the package's order,
    # or make it the package's batch (its scans in its order; the others taken out, kept)
    batch: BatchChoice = 'keep_order'


class ImportFailure(BaseModel):
    model_config = ConfigDict(frozen=True)

    scan_id: str               # as the package names it
    name: str
    error: str


class ImportRun(BaseModel):
    model_config = ConfigDict(frozen=True)

    job_id: str
    received_id: str
    mode: Literal['copy', 'merge']
    state: Literal['working', 'finished']
    total: int
    done: int
    failures: List[ImportFailure] = []
    batch_id: Optional[str] = None   # the batch the scans went into here
    scan_ids: List[str] = []         # the scans made here so far, in the package's order


class FlawImportOrder(BaseModel):
    """
    A .flaw's import (M8 slice 10), as ImportOrder: copies, or a merge into the
    flaws here by their ids, only adding what's missing but where chosen.
    """
    model_config = ConfigDict(frozen=True, extra='forbid')

    mode: Literal['copy', 'merge']
    # merge: the flaws (package ids) whose inputs become the package's where they differ; None: every one
    inputs_from_package: Optional[List[str]] = None
    # merge: the flaws whose stress histogram becomes the package's where they differ; None: every one
    histograms_from_package: Optional[List[str]] = None
    batch: BatchChoice = 'keep_order'


class FlawImportFailure(BaseModel):
    model_config = ConfigDict(frozen=True)

    flaw_id: str               # as the package names it
    name: str
    error: str


class FlawImportRun(BaseModel):
    model_config = ConfigDict(frozen=True)

    job_id: str
    received_id: str
    mode: Literal['copy', 'merge']
    state: Literal['working', 'finished']
    total: int
    done: int
    failures: List[FlawImportFailure] = []
    batch_id: Optional[str] = None   # the flaw batch the flaws went into here
    flaw_ids: List[str] = []         # the flaws made here so far, in the package's order
