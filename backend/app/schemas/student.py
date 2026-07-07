from pydantic import BaseModel, Field
from typing import Optional


class LeaveRequest(BaseModel):
    title: Optional[str] = None
    start_time: str
    end_time: str
    reason: str
    annex: Optional[str] = None


class LeaveApprove(BaseModel):
    status: str = Field(..., pattern=r"^(approved|rejected)$")
    comment: Optional[str] = None


class FeedbackCreate(BaseModel):
    category: str
    title: str
    content: str
    priority: str = "普通"


class FeedbackHandle(BaseModel):
    solution: str
    status: str = "已解决"


class FeedbackRate(BaseModel):
    satisfaction: int = Field(..., ge=1, le=5)


class EmotionFeedbackCreate(BaseModel):
    student_id: int
    emotion_score: int = Field(..., ge=0, le=100)
    emotion_tag: Optional[str] = None
    remark: Optional[str] = None


class SelfAssessment(BaseModel):
    emotion_score: int = Field(..., ge=0, le=100)
    emotion_tag: Optional[str] = None
    remark: Optional[str] = None


class EmotionAnalysisRequest(BaseModel):
    text: str
    student_id: Optional[int] = None


class StudentCreate(BaseModel):
    real_name: str
    gender: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    education: Optional[str] = None
    target_country: Optional[str] = None
    project_type: Optional[str] = None
    enrollment_date: Optional[str] = None
    class_teacher_id: Optional[int] = None
    status: str = "在读"


class StudentUpdate(BaseModel):
    real_name: Optional[str] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    education: Optional[str] = None
    target_country: Optional[str] = None
    project_type: Optional[str] = None
    enrollment_date: Optional[str] = None
    class_teacher_id: Optional[int] = None
    status: Optional[str] = None
