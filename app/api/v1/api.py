from fastapi import APIRouter,Depends
from app.core.constants import ApiTag
from app.dependencies.auth import verify_api_key

from app.api.v1.chat.chat import router as chat_router
from app.api.v1.chat.simple import router as simple_chat_router
from app.api.v1.health import router as health_router
from app.api.v1.search import router as search_router
from app.api.v1.user import router as user_router
from app.api.v1.models import router as models_router
from app.api.v1.conversations import router as conversations_router
from app.api.v1.rag import router as rag_router
from app.api.v1.agents import router as agents_router
from app.api.v1.document import router as document_router
from app.api.v1.prompts import router as prompts_router
from app.api.v1.structured_outputs import router as structured_outputs_router
from app.api.v1.tool_calling import router as tool_calling_router
from app.api.v1.langchain_structured_outputs import router as langchain_structured_outputs_router
from app.api.v1.langchain_tools import router as langchain_tools_router
from app.api.v1.langchain_agents import router as langchain_agents_router
from app.api.v1.langchain_rag import router as langchain_rag_router
from app.api.v1.langchain_agent_rag import router as langchain_agent_rag_router
from app.api.v1.langgraph_persistence import router as langgraph_persistence_router
from app.api.v1.langgraph_hitl import router as langgraph_hitl_router
from app.api.v1.langgraph_memory import router as langgraph_memory_router
from app.api.v1.langgraph_multi_agent import router as langgraph_multi_agent_router
from app.api.v1.langgraph_ecommerce_agent import router as langgraph_ecommerce_agent_router
from app.api.v1.document_parsing import router as document_parsing_router
from app.api.v1.document_chunking import router as document_chunking_router
from app.api.v1.vector_knowledge import router as vector_knowledge_router
from app.api.v1.advanced_retrieval import router as advanced_retrieval_router
from app.api.v1.rag_evaluation import router as rag_evaluation_router

api_router = APIRouter()

# prefix表示这个 router 下面的所有接口，都加上统一前缀
# tags表示对接口进行分组后面在swagger查看接口会发现同属一个tags下的已经分好组了
api_router.include_router(health_router, tags=[ApiTag.HEALTH])
api_router.include_router(
    chat_router,
    tags=[ApiTag.CHAT],
    dependencies=[Depends(verify_api_key)]
)
api_router.include_router(
    simple_chat_router,
    tags=[ApiTag.CHAT],
    dependencies=[Depends(verify_api_key)]
)
api_router.include_router(
    search_router,
    tags=[ApiTag.SEARCH],
    dependencies=[Depends(verify_api_key)]
)
api_router.include_router(
    user_router,
    tags=[ApiTag.USERINFO],
    dependencies=[Depends(verify_api_key)]
)
api_router.include_router(
    models_router,
    tags=[ApiTag.MODELS],
    dependencies=[Depends(verify_api_key)]
)
api_router.include_router(
    conversations_router,
    tags=[ApiTag.CONVERSATIONS],
    dependencies=[Depends(verify_api_key)]
)
api_router.include_router(
    rag_router,
    tags=[ApiTag.RAG],
    dependencies=[Depends(verify_api_key)]
)
api_router.include_router(
    agents_router,
    tags=[ApiTag.AGENTS],
    dependencies=[Depends(verify_api_key)],
)
api_router.include_router(
    document_router,
    tags=[ApiTag.DOCUMENT],
    dependencies=[Depends(verify_api_key)],
)
api_router.include_router(
    prompts_router,
    tags=[ApiTag.PROMPTS],
    dependencies=[Depends(verify_api_key)],
)
api_router.include_router(
    structured_outputs_router,
    tags=["Structured Outputs"],
)
api_router.include_router(
    tool_calling_router,
    tags=["Tool Calling"],
)
api_router.include_router(
    langchain_structured_outputs_router,
    tags=["Langchain Structured Outputs"],
)
api_router.include_router(
    langchain_tools_router,
    tags=["Langchain Tools"],
)
api_router.include_router(
    langchain_agents_router,
    tags=["Langchain Agents"],
)
api_router.include_router(
    langchain_rag_router,
    tags=["Langchain RAG"],
)
api_router.include_router(
    langchain_agent_rag_router,
    tags=["Langchain Aeent RAG"],
)
api_router.include_router(
    langgraph_persistence_router,
    tags=["LangGraph Persistence"],
)
api_router.include_router(
    langgraph_hitl_router,
    tags=["LangGraph Hitl"],
)
api_router.include_router(
    langgraph_memory_router,
    tags=["LangGraph Memory"],
)
api_router.include_router(
    langgraph_multi_agent_router,
    tags=["LangGraph Multi Agent"],
)
api_router.include_router(
    langgraph_ecommerce_agent_router,
    tags=["Project 2 - LangGraph Ecommerce Agent"],
)
api_router.include_router(
    document_parsing_router,
    tags=["Document Parsing"],
)
api_router.include_router(
    document_chunking_router,
    tags=["Document Chunking"],
)
api_router.include_router(
    vector_knowledge_router,
    tags=["vector Knowledge"],
)
api_router.include_router(
    advanced_retrieval_router,
    tags=["Advanced Retrieval"],
)
api_router.include_router(
    rag_evaluation_router,
    tags=["RAG Evaluation"],
)