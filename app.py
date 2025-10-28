import os
from typing import Any, List, Optional

import uvicorn
from dbos import DBOSClient
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="DBOS Workflows")

# Initialize DBOS Client
system_database_url = os.environ.get("DBOS_SYSTEM_DATABASE_URL")
if not system_database_url:
    raise ValueError("DBOS_SYSTEM_DATABASE_URL environment variable is required")

client = DBOSClient(system_database_url=system_database_url)


# Request/Response Models
class WorkflowsQueryRequest(BaseModel):
    workflow_ids: Optional[List[str]] = None
    status: Optional[str | List[str]] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    name: Optional[str] = None
    app_version: Optional[str] = None
    limit: Optional[int] = 100
    offset: Optional[int] = 0
    sort_desc: bool = True
    workflow_id_prefix: Optional[str] = None


class QueuesQueryRequest(BaseModel):
    queue_name: Optional[str] = None
    status: Optional[str | List[str]] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    name: Optional[str] = None
    limit: Optional[int] = 100
    offset: Optional[int] = 0


class ForkWorkflowRequest(BaseModel):
    start_step: int
    application_version: Optional[str] = None


class SendMessageRequest(BaseModel):
    message: Any
    topic: Optional[str] = None


# Workflow Management Endpoints
@app.post("/api/workflows")
def list_workflows(request: WorkflowsQueryRequest):
    """List workflows matching the query criteria."""
    try:
        workflows = client.list_workflows(
            workflow_ids=request.workflow_ids,
            status=request.status,
            start_time=request.start_time,
            end_time=request.end_time,
            name=request.name,
            app_version=request.app_version,
            limit=request.limit,
            offset=request.offset,
            sort_desc=request.sort_desc,
            workflow_id_prefix=request.workflow_id_prefix,
        )

        return {
            "workflows": [
                {
                    "workflow_id": w.workflow_id,
                    "status": w.status,
                    "name": w.name,
                    "created_at": w.created_at,
                    "updated_at": w.updated_at,
                    "app_version": w.app_version,
                    "queue_name": w.queue_name,
                    "authenticated_user": w.authenticated_user,
                    "recovery_attempts": w.recovery_attempts,
                }
                for w in workflows
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/queues")
def list_queued_workflows(request: QueuesQueryRequest):
    """List currently enqueued workflows."""
    try:
        workflows = client.list_queued_workflows(
            queue_name=request.queue_name,
            status=request.status,
            start_time=request.start_time,
            end_time=request.end_time,
            name=request.name,
            limit=request.limit,
            offset=request.offset,
        )

        return {
            "workflows": [
                {
                    "workflow_id": w.workflow_id,
                    "status": w.status,
                    "name": w.name,
                    "created_at": w.created_at,
                    "updated_at": w.updated_at,
                    "queue_name": w.queue_name,
                }
                for w in workflows
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows/{workflow_id}")
def workflow_detail(workflow_id: str):
    """Get detailed information about a specific workflow."""
    try:
        handle = client.retrieve_workflow(workflow_id)
        status = handle.get_status()

        return {
            "workflow_id": status.workflow_id,
            "status": status.status,
            "name": status.name,
            "created_at": status.created_at,
            "updated_at": status.updated_at,
            "app_version": status.app_version,
            "queue_name": status.queue_name,
            "recovery_attempts": status.recovery_attempts,
            "authenticated_user": status.authenticated_user,
            "class_name": status.class_name,
            "config_name": status.config_name,
            "input": status.input,
            "output": status.output,
            "error": str(status.error) if status.error else None,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows/{workflow_id}/steps")
def workflow_steps(workflow_id: str):
    """Get the steps of a workflow."""
    try:
        steps = client.list_workflow_steps(workflow_id)

        return {
            "steps": [
                {
                    "function_id": step["function_id"],
                    "function_name": step["function_name"],
                    "output": step["output"],
                    "error": str(step["error"]) if step["error"] else None,
                    "child_workflow_id": step["child_workflow_id"],
                }
                for step in steps
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/workflows/{workflow_id}/cancel")
def cancel_workflow(workflow_id: str):
    """Cancel a workflow."""
    try:
        client.cancel_workflow(workflow_id)
        return {"status": "cancelled"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/workflows/{workflow_id}/resume")
def resume_workflow(workflow_id: str):
    """Resume a workflow."""
    try:
        handle = client.resume_workflow(workflow_id)
        return {"status": "resumed", "workflow_id": handle.workflow_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/workflows/{workflow_id}/restart")
def restart_workflow(workflow_id: str):
    """Restart a workflow from the beginning."""
    try:
        # Fork from step 1 (restart)
        new_handle = client.fork_workflow(workflow_id, start_step=1)
        return {"status": "restarted", "new_workflow_id": new_handle.workflow_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/workflows/{workflow_id}/fork")
def fork_workflow(workflow_id: str, request: ForkWorkflowRequest):
    """Fork a workflow from a specific step."""
    try:
        handle = client.fork_workflow(
            workflow_id,
            start_step=request.start_step,
            application_version=request.application_version,
        )
        return {"status": "forked", "new_workflow_id": handle.workflow_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/workflows/{workflow_id}/send")
def send_message(workflow_id: str, request: SendMessageRequest):
    """Send a message to a workflow."""
    try:
        client.send(workflow_id, request.message, request.topic)
        return {"status": "sent"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows/{workflow_id}/events")
def workflow_events(workflow_id: str):
    """Get all events published by a workflow."""
    try:
        # Access the internal _sys_db to get all events
        events = client._sys_db.get_all_events(workflow_id)
        return {"events": events}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflows/{workflow_id}/event/{key}")
def workflow_event(workflow_id: str, key: str, timeout_seconds: float = 0):
    """Get a specific event from a workflow."""
    try:
        value = client.get_event(workflow_id, key, timeout_seconds=timeout_seconds)
        return {"key": key, "value": value}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy", "database": system_database_url.split("@")[-1]}


# Serve static files and SPA
@app.get("/", response_class=HTMLResponse)
def index():
    """Serve the main UI."""
    with open("static/index.html") as f:
        return HTMLResponse(content=f.read())


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
