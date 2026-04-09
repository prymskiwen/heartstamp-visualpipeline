from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Any, Optional
from datetime import datetime

class TaskStatus(str, Enum):
    PENDING = "PENDING"
    ANALYZING = "ANALYZING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class PrintPreflightMetadata(BaseModel):
    """Strict schema reflecting physical print domain requirements (PDF/X, CMYK, 300 DPI)"""
    dpi_estimated: Optional[int] = Field(None, description="Calculated DPI of the artifact")
    color_space: Optional[str] = Field(None, description="e.g., CMYK, RGB, GRAYSCALE")
    has_bleed_margins: Optional[bool] = Field(None, description="True if artifact respects the 0.125in bleed requirement")
    is_print_ready: Optional[bool] = Field(None, description="Passes all pre-flight physical constraints")

class LayoutAnalysisTask(BaseModel):
    id: str
    filename: str
    file_hash: Optional[str] = None
    status: TaskStatus
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class TaskSubmissionResponse(BaseModel):
    id: str
    status: TaskStatus
    message: str