from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import uvicorn
from models import AudienceSyncRequest, ForgetRequest, TaskResponse, ErrorResponse
from services import AudienceSyncService, ForgetService
from task_queue import TaskQueue
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Audience Management API", version="1.0.0")

# Initialize services
task_queue = TaskQueue()
audience_service = AudienceSyncService(task_queue)
forget_service = ForgetService(task_queue)

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content=ErrorResponse(error="validation_error", message=str(exc)).dict()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unexpected error: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(error="internal_error", message="An unexpected error occurred").dict()
    )

@app.post("/audience-sync", response_model=TaskResponse)
async def audience_sync(request: AudienceSyncRequest, background_tasks: BackgroundTasks):
    """
    Sync audience data across platforms asynchronously.
    Returns task ID for tracking progress.
    """
    try:
        task_id = await audience_service.sync_audience(request, background_tasks)
        return TaskResponse(
            task_id=task_id,
            status="queued",
            message="Audience sync task queued successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Audience sync error: {e}")
        raise HTTPException(status_code=500, detail="Failed to queue audience sync task")

@app.post("/forget", response_model=TaskResponse)
async def forget_user_data(request: ForgetRequest, background_tasks: BackgroundTasks):
    """
    Delete/anonymize user data asynchronously for GDPR compliance.
    Returns task ID for tracking progress.
    """
    try:
        task_id = await forget_service.forget_user_data(request, background_tasks)
        return TaskResponse(
            task_id=task_id,
            status="queued",
            message="Data deletion task queued successfully"
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Forget request error: {e}")
        raise HTTPException(status_code=500, detail="Failed to queue data deletion task")

@app.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """Get status of a background task."""
    task_status = task_queue.get_task_status(task_id)
    if not task_status:
        raise HTTPException(status_code=404, detail="Task not found")
    return task_status

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)