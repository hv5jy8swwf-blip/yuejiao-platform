from pydantic import BaseModel, Field
from typing import Optional


class ReportGenerate(BaseModel):
    report_type: str
    report_date: str
    time_range: Optional[str] = None
