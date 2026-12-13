from typing import Optional, Sequence
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.trace import AgentRunTraceCreate
from app.models.agent_run_traces import AgentRunTrace


class AgentRunTraceRepo:
    @staticmethod
    async def create(
        db: AsyncSession,
        data: AgentRunTraceCreate,
    ) -> AgentRunTrace:
        entity = AgentRunTrace(
            id=str(uuid4().hex),
            trace_id=data.trace_id,
            conversation_id=data.conversation_id,
            thread_id=data.thread_id,
            tenant_id=data.tenant_id,
            agent_name=data.agent_name,
            input_summary=data.input_summary,
            output_summary=data.output_summary,
            next_agent=data.next_agent,
            reason=data.reason,
            success=data.success,
            error_msg=data.error_msg,
        )
        db.add(entity)
        await db.commit()
        await db.refresh(entity)
        return entity

    @staticmethod
    async def list_by_trace_id(
        db: AsyncSession,
        tenant_id: str,
        trace_id: str,
    ) -> Sequence[AgentRunTrace]:
        stmt = (
            select(AgentRunTrace)
            .where(AgentRunTrace.tenant_id == tenant_id)
            .where(AgentRunTrace.trace_id == trace_id)
            .order_by(AgentRunTrace.created_at.asc())
        )
        res = await db.execute(stmt)
        return res.scalars().all()

    @staticmethod
    async def get_by_id(
        db: AsyncSession,
        tenant_id: str,
        trace_id: str,
        id: str,
    ) -> Optional[AgentRunTrace]:
        stmt = (
            select(AgentRunTrace)
            .where(AgentRunTrace.tenant_id == tenant_id)
            .where(AgentRunTrace.trace_id == trace_id)
            .where(AgentRunTrace.id == id)
        )
        res = await db.execute(stmt)
        return res.scalar_one_or_none()
