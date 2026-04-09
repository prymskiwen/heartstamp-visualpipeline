import uuid
import hashlib
from typing import List
from fastapi import APIRouter, UploadFile, File, BackgroundTasks, Depends, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.task import LayoutAnalysisTask, TaskSubmissionResponse
from app.repositories.task_queue import AnalysisTaskQueue
from app.services.analysis_engine import LayoutAnalysisEngine
from app.core.config import settings
from app.core.exceptions import ArtifactValidationError, PayloadSizeExceededError, TaskNotFoundError
from app.core.database import get_db

import logging

logger = logging.getLogger(__name__)
router = APIRouter()

def get_task_queue(db: AsyncSession = Depends(get_db)) -> AnalysisTaskQueue:
    return AnalysisTaskQueue(db=db)

def get_analysis_engine(queue: AnalysisTaskQueue = Depends(get_task_queue)) -> LayoutAnalysisEngine:
    return LayoutAnalysisEngine(queue=queue)

@router.post("/tasks", response_model=TaskSubmissionResponse, tags=["Pipeline"])
async def submit_artifact_for_processing(
    request: Request,
    background_tasks: BackgroundTasks,
    artifact: UploadFile = File(...),
    queue: AnalysisTaskQueue = Depends(get_task_queue),
    engine: LayoutAnalysisEngine = Depends(get_analysis_engine)
):
    trace_id = request.headers.get("X-Trace-Id", str(uuid.uuid4()))
    logger.info(f"[Trace: {trace_id}] Received print artifact: {artifact.filename}")

    if artifact.content_type not in settings.SUPPORTED_MIME_TYPES:
        raise ArtifactValidationError(f"Unsupported format. Expected one of: {', '.join(settings.SUPPORTED_MIME_TYPES)}")

    artifact_bytes = await artifact.read()
    
    if len(artifact_bytes) > settings.MAX_PAYLOAD_SIZE_BYTES:
        raise PayloadSizeExceededError("Artifact exceeds the 10MB processing limit.")

    artifact_hash = hashlib.sha256(artifact_bytes).hexdigest()
    existing_task = await queue.get_task_by_hash(artifact_hash)
    
    if existing_task:
        logger.info(f"[Trace: {trace_id}] Duplicate artifact detected. Returning existing task {existing_task.id}")
        return TaskSubmissionResponse(
            id=existing_task.id,
            status=existing_task.status,
            message="Artifact previously submitted. Returning active task ID."
        )

    task_id = str(uuid.uuid4())
    await queue.queue_task(task_id=task_id, filename=artifact.filename, file_hash=artifact_hash)
    
    background_tasks.add_task(
        engine.process_artifact,
        task_id=task_id,
        artifact_bytes=artifact_bytes,
        filename=artifact.filename,
        mime_type=artifact.content_type
    )

    # Immediately fetch the job to verify state
    task = await queue.get_task(task_id)

    return TaskSubmissionResponse(
        id=task_id,
        status=task.status,
        message="Artifact queued for visual processing."
    )

@router.get("/tasks", response_model=List[LayoutAnalysisTask], tags=["Pipeline"])
async def list_processing_tasks(
    limit: int = Query(50, ge=1, le=100, description="Number of tasks to retrieve"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    queue: AnalysisTaskQueue = Depends(get_task_queue)
):
    return await queue.list_tasks(limit=limit, offset=offset)

@router.get("/tasks/{task_id}", response_model=LayoutAnalysisTask, tags=["Pipeline"])
async def get_task_status(
    task_id: str,
    queue: AnalysisTaskQueue = Depends(get_task_queue)
):
    task = await queue.get_task(task_id)
    if not task:
        raise TaskNotFoundError(task_id)
    return task