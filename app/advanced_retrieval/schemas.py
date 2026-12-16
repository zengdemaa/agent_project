from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from app.vector_knowledge.schemas import VectorSearchResult


class RetrievalMode(str, Enum):
    VECTOR = "vector"# 只向量召回
    KEYWORD = "keyword"# 只关键词召回
    HYBRID = "hybrid"# 两者都捞，再融合打分

# 预处理结果
# 输出的是一条优化后的查询 + 配套过滤条件
@dataclass
class QueryRewriteResult:
    original_query: str
    rewritten_query: str
    intent: str
    keywords: list[str]
    filters: dict[str, Any] = field(default_factory=dict)

# 预处理结果
# 多查询扩展
@dataclass
class MultiQueryResult:
    original_query: str
    queries: list[str]


@dataclass
class KeywordSearchResult:
    chunk_id: str
    document_id: str
    content: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class HybridSearchResult:
    chunk_id: str
    document_id: str
    content: str
    vector_score: float = 0.0
    keyword_score: float = 0.0
    final_score: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)
    matched_by: list[str] = field(default_factory=list)


@dataclass
class RetrievalConfig:
    # vector / keyword / hybrid检索方式
    mode: RetrievalMode = RetrievalMode.HYBRID
    # 最终返回多少条
    top_k: int = 5
    # 先召回多少候选
    candidate_k: int = 20
    # 向量分数权重
    vector_weight: float = 0.7
    # 关键词分数权重
    keyword_weight: float = 0.3
    # 是否启用问题改写
    use_query_rewrite: bool = True
    # 是否启用多 query 扩展
    use_multi_query: bool = True
    # 是否启用多样性选择
    use_mmr: bool = True
    # 是否启用重排
    use_rerank: bool = True
    # 低分兜底阈值
    min_score: float = 0.05
    # 上下文最大长度
    max_context_chars: int = 2000
    # 元数据过滤
    metadata_filter: dict[str, Any] | None = None


@dataclass
class AdvancedRetrievalRequest:
    query: str
    config: RetrievalConfig = field(default_factory=RetrievalConfig)


@dataclass
class AdvancedRetrievalResponse:
    original_query: str
    rewritten_query: str
    queries: list[str]
    results: list[HybridSearchResult]
    context: str
    sources: list[dict[str, Any]]
    fallback_reason: str | None = None
    debug: dict[str, Any] = field(default_factory=dict)