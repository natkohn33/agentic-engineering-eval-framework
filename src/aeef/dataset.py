"""Bounded, read-only fixture access with symlink and traversal containment."""

import hashlib
from pathlib import Path

from aeef.models import Category, Fixture, Observation

MAX_BYTES = 128_000


def read_fixture(root: Path, name: str) -> Fixture:
    root = root.resolve(strict=True)
    path = (root / name).resolve(strict=True)
    if not path.is_relative_to(root) or path.suffix != ".json" or not path.is_file():
        raise ValueError("fixture outside authorized root or invalid type")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("fixture exceeds size limit")
    return Fixture.model_validate_json(raw)


def load_split(root: Path, split: str) -> list[Fixture]:
    if split not in {"development", "evaluation"}:
        raise ValueError("invalid split")
    folder = root / split
    fixtures = [read_fixture(folder, p.name) for p in sorted(folder.glob("*.json"))]
    if not fixtures or len({f.id for f in fixtures}) != len(fixtures):
        raise ValueError("empty split or duplicate IDs")
    for f in fixtures:
        ids = {e.id for e in f.observation.events}
        if not set(f.expected.supporting_ids).issubset(ids):
            raise ValueError("oracle references missing evidence")
        if f.expected.should_abstain != (f.expected.category == Category.UNKNOWN):
            raise ValueError("inconsistent oracle")
    return fixtures


def digest(observation: Observation) -> str:
    return hashlib.sha256(observation.model_dump_json().encode()).hexdigest()


def validate_splits(root: Path) -> None:
    dev, evaluation = load_split(root, "development"), load_split(root, "evaluation")
    if {f.id for f in dev} & {f.id for f in evaluation}:
        raise ValueError("split ID contamination")
    if {digest(f.observation) for f in dev} & {digest(f.observation) for f in evaluation}:
        raise ValueError("duplicate observation across splits")
