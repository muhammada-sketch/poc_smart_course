"""
Analytics response schemas
"""
from pydantic import BaseModel
from datetime import date, datetime
from typing import List, Optional


class UserStatsOut(BaseModel):
    """User statistics output"""
    total_students: int
    total_instructors: int
    total_admins: int
    last_updated: datetime

    class Config:
        from_attributes = True


class CourseStatsOut(BaseModel):
    """Course statistics output"""
    total_courses: int
    total_published_courses: int
    total_draft_courses: int
    last_updated: datetime

    class Config:
        from_attributes = True


class EnrollmentStatsOut(BaseModel):
    """Enrollment statistics output"""
    date: date
    new_enrollments: int
    total_enrollments: int
    active_enrollments: int
    completed_enrollments: int

    class Config:
        from_attributes = True


class CompletionStatsOut(BaseModel):
    """Completion rate statistics output"""
    total_enrollments: int
    completed_enrollments: int
    in_progress_enrollments: int
    completion_rate: float
    average_completion_time_days: Optional[float] = None
    last_updated: datetime

    class Config:
        from_attributes = True


class CoursePopularityOut(BaseModel):
    """Popular course output"""
    course_id: int
    course_title: Optional[str]
    enrollment_count: int
    completion_count: int
    completion_rate: float
    popularity_score: float

    class Config:
        from_attributes = True


class AIUsageStatsOut(BaseModel):
    """AI usage statistics output"""
    date: date
    total_interactions: int
    unique_users: int
    total_questions: int
    total_summaries: int
    total_quizzes: int

    class Config:
        from_attributes = True


class OverviewStats(BaseModel):
    """
    Overview of all metrics
    """
    user_stats: UserStatsOut
    course_stats: CourseStatsOut
    completion_stats: CompletionStatsOut
    popular_courses: List[CoursePopularityOut]
