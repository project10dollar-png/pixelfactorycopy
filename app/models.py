from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4
from pydantic import BaseModel, Field, model_validator

class BatchRequest(BaseModel):
    prompts: list[str] = Field(min_length=1, max_length=100)
    count_per_prompt: int = Field(default=1, ge=1, le=100)
    width: int = Field(default=1024, ge=256, le=2048)
    height: int = Field(default=1024, ge=256, le=2048)
    format: Literal["png", "jpg", "webp"] = "png"
    style: str | None = Field(default=None, max_length=120)

    @model_validator(mode="after")
    def limit_total(self):
        if len(self.prompts) * self.count_per_prompt > 100:
            raise ValueError("A batch may contain at most 100 images.")
        if any(not p.strip() for p in self.prompts):
            raise ValueError("Prompts cannot be empty.")
        return self

class Job(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    batch_id: str
    prompt: str
    width: int
    height: int
    format: str
    status: Literal["queued", "running", "completed", "failed", "awaiting_gpu"] = "queued"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    output_url: str | None = None
    error: str | None = None

class Batch(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "queued"
    jobs: list[Job] = []
