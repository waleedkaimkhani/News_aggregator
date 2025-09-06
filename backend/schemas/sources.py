from typing import Optional

from pydantic import BaseModel


class SourceOut(BaseModel):
    name: str
    website: Optional[str] = None

    class Config:
        from_attributes = True
