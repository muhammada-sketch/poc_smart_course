"""Analytics models"""
from app.models.metrics import (
    UserStats,
    CourseStats,
    EnrollmentStats,
    CompletionStats,
    CoursePopularity,
    AIUsageStats
)

__all__ = [
    "UserStats",
    "CourseStats",
    "EnrollmentStats",
    "CompletionStats",
    "CoursePopularity",
    "AIUsageStats"
]
