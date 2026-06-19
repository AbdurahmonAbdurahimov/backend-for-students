from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime


class CourseCreate(BaseModel):
    name: str
    description: Optional[str] = None
    duration_weeks: int = 4

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Course name must be at least 2 characters")
        return v

    @field_validator("duration_weeks")
    @classmethod
    def validate_duration(cls, v: int) -> int:
        if v < 1 or v > 104:
            raise ValueError("Duration must be between 1 and 104 weeks")
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "FastAPI",
                    "description": "Build REST APIs with FastAPI and Python",
                    "duration_weeks": 6,
                }
            ]
        }
    }


class CourseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    duration_weeks: Optional[int] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if len(v) < 2:
                raise ValueError("Course name must be at least 2 characters")
        return v

    @field_validator("duration_weeks")
    @classmethod
    def validate_duration(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and (v < 1 or v > 104):
            raise ValueError("Duration must be between 1 and 104 weeks")
        return v


class CourseResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    duration_weeks: int
    created_at: datetime

    model_config = {"from_attributes": True}


class CourseListResponse(BaseModel):
    items: List[CourseResponse]
    page: int
    page_size: int
    total: int
    total_pages: int
