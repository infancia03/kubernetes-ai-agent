from typing import Any

from pydantic import BaseModel


class InvestigationResponse(BaseModel):
    status: str
    investigation: dict[str, Any]
