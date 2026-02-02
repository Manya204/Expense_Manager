from pydantic import BaseModel
from typing import Dict, Optional


class SplitRequest(BaseModel):
    extra_params: Optional[Dict] = None
