from typing import Any

from pydantic import BaseModel, ConfigDict, Field, PastDatetime


class SpaceStation(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    station_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=1, max_length=50)
    crew_size: int = Field(ge=1, le=20)
    power_level: float = Field(ge=0.0, le=100.0)
    oxygen_level: float = Field(ge=0.0, le=100.0)
    last_maintenance: PastDatetime | None = None
    is_operational: bool = True
    notes: str | None = Field(default=None, max_length=200)

    def model_post_init(self, context: Any) -> None:
        print("Valid station created:")
