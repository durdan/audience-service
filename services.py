import uuid
import asyncio
import logging
from fastapi import BackgroundTasks
from models import AudienceSyncRequest, ForgetRequest
from task_queue import TaskQueue

logger = logging.getLogger(__name__)

class AudienceSyncService:
    def __init__(self, task_queue: TaskQueue):
        self.task_queue = task_queue

    async def sync_audience(self, request: AudienceSyncRequest, background_tasks: BackgroundTasks) -> str:
        """Queue audience sync task and return task ID."""
        task_id = str(uuid.uuid4())
        
        # Add task to queue
        self.task_queue.add_task(task_id, "audience_sync", "queued")
        
        # Schedule background processing
        background_tasks.add_task(self._process_audience_sync, task_id, request)
        
        return task_id

    async def _process_audience_sync(self, task_id: str, request: AudienceSyncRequest):
        """Process audience sync in background."""
        try:
            self.task_queue.update_task_status(task_id, "processing")
            logger.info(f"Starting audience sync task {task_id}")
            
            # Simulate processing time based on volume
            processing_time = min(len(request.user_ids) * 0.01, 30)  # Max 30 seconds
            await asyncio.sleep(processing_time)
            
            # Simulate sync logic
            for platform in request.target_platforms:
                logger.info(f"Syncing {len(request.user_ids)} users to {platform}")
                await asyncio.sleep(0.5)  # Simulate API calls
            
            self.task_queue.update_task_status(task_id, "completed", 
                                             f"Synced {len(request.user_ids)} users to {len(request.target_platforms)} platforms")
            logger.info(f"Completed audience sync task {task_id}")
            
        except Exception as e:
            logger.error(f"Audience sync task {task_id} failed: {e}")
            self.task_queue.update_task_status(task_id, "failed", str(e))

class ForgetService:
    def __init__(self, task_queue: TaskQueue):
        self.task_queue = task_queue

    async def forget_user_data(self, request: ForgetRequest, background_tasks: BackgroundTasks) -> str:
        """Queue forget task and return task ID."""
        task_id = str(uuid.uuid4())
        
        # Add task to queue
        self.task_queue.add_task(task_id, "forget", "queued")
        
        # Schedule background processing
        background_tasks.add_task(self._process_forget_request, task_id, request)
        
        return task_id

    async def _process_forget_request(self, task_id: str, request: ForgetRequest):
        """Process forget request in background."""
        try:
            self.task_queue.update_task_status(task_id, "processing")
            logger.info(f"Starting forget task {task_id}")
            
            # Simulate processing time based on volume and retention
            base_time = len(request.user_ids) * 0.02
            retention_factor = 1 + (request.retention_days * 0.1)
            processing_time = min(base_time * retention_factor, 60)  # Max 60 seconds
            await asyncio.sleep(processing_time)
            
            # Simulate forget logic
            action = "anonymized" if request.anonymize_only else "deleted"
            for platform in request.platforms:
                logger.info(f"{action.capitalize()} {len(request.user_ids)} users from {platform}")
                await asyncio.sleep(0.3)  # Simulate API calls
            
            self.task_queue.update_task_status(task_id, "completed",
                                             f"{action.capitalize()} {len(request.user_ids)} users from {len(request.platforms)} platforms")
            logger.info(f"Completed forget task {task_id}")
            
        except Exception as e:
            logger.error(f"Forget task {task_id} failed: {e}")
            self.task_queue.update_task_status(task_id, "failed", str(e))