from typing import List, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.task import TaskModel
from app.schemas.task import LayoutAnalysisTask, TaskStatus

class AnalysisTaskQueue:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def queue_task(self, task_id: str, filename: str, file_hash: Optional[str] = None) -> LayoutAnalysisTask:
        db_task = TaskModel(
            id=task_id,
            filename=filename,
            file_hash=file_hash,
            status=TaskStatus.PENDING.value
        )
        self.db.add(db_task)
        await self.db.commit()
        await self.db.refresh(db_task)
        return LayoutAnalysisTask.model_validate(db_task)

    async def get_task(self, task_id: str) -> Optional[LayoutAnalysisTask]:
        result = await self.db.execute(select(TaskModel).where(TaskModel.id == task_id))
        db_task = result.scalar_one_or_none()
        if db_task:
            return LayoutAnalysisTask.model_validate(db_task)
        return None
        
    async def get_task_by_hash(self, file_hash: str) -> Optional[LayoutAnalysisTask]:
        result = await self.db.execute(select(TaskModel).where(TaskModel.file_hash == file_hash))
        db_task = result.scalar_one_or_none()
        if db_task:
            return LayoutAnalysisTask.model_validate(db_task)
        return None

    async def list_tasks(self, limit: int = 50, offset: int = 0) -> List[LayoutAnalysisTask]:
        result = await self.db.execute(select(TaskModel).order_by(TaskModel.created_at.desc()).offset(offset).limit(limit))
        db_tasks = result.scalars().all()
        return [LayoutAnalysisTask.model_validate(t) for t in db_tasks]

    async def update_task_status(self, task_id: str, status: TaskStatus, result_payload: Optional[dict] = None, error: Optional[str] = None) -> Optional[LayoutAnalysisTask]:
        result = await self.db.execute(select(TaskModel).where(TaskModel.id == task_id))
        db_task = result.scalar_one_or_none()
        if db_task:
            db_task.status = status.value
            if result_payload is not None:
                db_task.result = result_payload
            if error is not None:
                db_task.error = error
            if status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
                db_task.completed_at = datetime.utcnow()
            await self.db.commit()
            await self.db.refresh(db_task)
            return LayoutAnalysisTask.model_validate(db_task)
        return None