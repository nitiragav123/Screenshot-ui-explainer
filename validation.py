import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Control(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=120)

    type: Literal[
        "button",
        "text_input",
        "password_input",
        "checkbox",
        "radio",
        "dropdown",
        "link",
        "tab",
        "menu",
        "icon",
        "other"
    ]

    visible_text: str | None = None

    description: str = Field(
        min_length=1,
        max_length=500
    )

    certainty: Literal["high", "medium", "low"]

    visible_state: str | None = None


class UIAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid")

    page_type: str | None = None

    controls: list[Control] = Field(
        default_factory=list,
        max_length=100
    )

    uncertainties: list[str] = Field(
        default_factory=list,
        max_length=50
    )

    limitations: list[str] = Field(
        default_factory=list,
        max_length=50
    )


def validate_analysis(raw: str) -> UIAnalysis:
    try:
        data = json.loads(raw)
        return UIAnalysis.model_validate(data)

    except (
        json.JSONDecodeError,
        ValidationError,
        TypeError
    ) as error:

        raise ValueError(
            f"Invalid model output: {error}"
        ) from error
