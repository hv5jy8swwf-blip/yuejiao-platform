from pydantic import BaseModel, Field
from typing import Optional


class DailyReportCreate(BaseModel):
    report_date: str = Field(..., description="日报日期")
    content: str = Field(..., description="日报内容")


class DailyReportAiGenerate(BaseModel):
    content: str = Field(..., description="口述内容")
    report_date: Optional[str] = Field(None, description="日报日期")


class OrgQuery(BaseModel):
    query: str = Field(..., description="自然语言查询")


class ScoreCreate(BaseModel):
    student_id: int
    course_name: str
    score: float
    grade_level: Optional[str] = None
    semester: Optional[str] = None
    exam_type: Optional[str] = None
    remark: Optional[str] = None
