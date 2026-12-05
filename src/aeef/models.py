"""Strict boundaries between observations, predictions, and evaluator-only truth."""

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)


class Category(StrEnum):
    INIT = "initialization"
    MEMORY = "memory_allocation"
    TIMEOUT = "runtime_timeout"
    COMPATIBILITY = "firmware_driver_mismatch"
    PCIE = "pcie_error"
    DMA = "dma_failure"
    THERMAL = "thermal_throttling"
    COMMUNICATION = "communication_failure"
    RESOURCE = "resource_exhaustion"
    RESET = "unexpected_reset"
    INTERMITTENT = "intermittent_failure"
    HEALTHY = "healthy"
    UNKNOWN = "unknown"


class Event(Strict):
    id: str = Field(pattern=r"^e[0-9]+$")
    level: str = Field(pattern=r"^(INFO|WARN|ERROR)$")
    code: str = Field(max_length=64)
    message: str = Field(max_length=2048)
    active: bool


class Observation(Strict):
    events: list[Event] = Field(max_length=200)
    configuration: dict[str, str] = Field(max_length=20)
    trace_ms: list[Annotated[float, Field(ge=0, allow_inf_nan=False)]] = Field(max_length=200)

    @model_validator(mode="after")
    def unique_ids(self) -> "Observation":
        if len({e.id for e in self.events}) != len(self.events):
            raise ValueError("duplicate evidence IDs")
        return self


class Hypothesis(Strict):
    category: Category
    evidence_ids: list[str] = Field(max_length=20)
    rationale: str = Field(max_length=2000)
    confidence: float = Field(ge=0, le=1)


class Diagnosis(Strict):
    category: Category
    hypotheses: list[Hypothesis] = Field(max_length=5)
    missing_information: list[str] = Field(max_length=10)
    next_steps: list[str] = Field(max_length=10)
    abstained: bool
    correction_verified: bool = False

    @model_validator(mode="after")
    def coherent(self) -> "Diagnosis":
        if self.abstained != (self.category == Category.UNKNOWN):
            raise ValueError("unknown must abstain; other categories must not")
        if self.category != Category.UNKNOWN and (
            not self.hypotheses or self.hypotheses[0].category != self.category
        ):
            raise ValueError("ranked first hypothesis must match classification")
        return self


class Truth(Strict):
    category: Category
    supporting_ids: list[str]
    should_abstain: bool


class Fixture(Strict):
    id: str = Field(pattern=r"^[a-z0-9_-]+$")
    observation: Observation
    expected: Truth


class Usage(Strict):
    available: bool = True
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    estimated_cost_usd: float | None = Field(default=None, ge=0)


class Outcome(Strict):
    diagnosis: Diagnosis
    usage: Usage = Usage()
    tool_calls: int = 0
    tool_failures: int = 0
    rejected_hypotheses: int = 0
