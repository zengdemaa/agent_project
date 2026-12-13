from datetime import datetime
from pydantic import BaseModel, Field


class AgentRunTraceCreate(BaseModel):
    trace_id: str
    conversation_id: str
    thread_id: str
    tenant_id: str
    agent_name: str
    input_summary: str | None = None
    output_summary: str | None = None
    next_agent: str | None = None
    reason: str | None = None
    success: bool
    error_msg: str | None = None


class AgentRunTraceOut(AgentRunTraceCreate):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True
