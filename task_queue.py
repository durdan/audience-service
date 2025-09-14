from typing import Dict, Optional
import time
from dataclasses import dataclass

@dataclass
class TaskStatus:
    task_id: str
    task_type: str
    status: str
    message: str = ""
    created_at: float = None
    updated_at: float = None

class TaskQueue:
    """Simple in-memory task queue for tracking async operations."""
    
    def __init__(self):
        self._tasks: Dict[str, TaskStatus] = {}

    def add_task(self, task_id: str, task_type: str, status: str) -> None:
        """Add a new task to the queue."""
        now = time.time()
        self._tasks[task_id] = TaskStatus(
            task_id=task_id,
            task_type=task_type,
            status=status,
            created_at=now,
            updated_at=now
        )

    def update_task_status(self, task_id: str, status: str, message: str = "") -> None:
        """Update task status and message."""
        if task_id in self._tasks:
            self._tasks[task_id].status = status
            self._tasks[task_id].message = message
            self._tasks[task_id].updated_at = time.time()

    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """Get task status by ID."""
        if task_id not in self._tasks:
            return None
        
        task = self._tasks[task_id]
        return {
            "task_id": task.task_id,
            "task_type": task.task_type,
            "status": task.status,
            "message": task.message,
            "created_at": task.created_at,
            "updated_at": task.updated_at
        }

    def cleanup_old_tasks(self, max_age_seconds: int = 3600) -> None:
        """Remove tasks older than max_age_seconds."""
        now = time.time()
        old_tasks = [
            task_id for task_id, task in self._tasks.items()
            if now - task.created_at > max_age_seconds
        ]
        for task_id in old_tasks:
            del self._tasks[task_id]