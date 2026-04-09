class PipelineBaseException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class ArtifactValidationError(PipelineBaseException):
    def __init__(self, message: str):
        super().__init__(message, status_code=415)

class PayloadSizeExceededError(PipelineBaseException):
    def __init__(self, message: str):
        super().__init__(message, status_code=413)

class TaskNotFoundError(PipelineBaseException):
    def __init__(self, task_id: str):
        super().__init__(f"Processing task {task_id} not found.", status_code=404)