from typing import Literal

from pydantic import BaseModel, Field


class IntentClassificationResult(BaseModel):
    # intent 锁模型返回的枚举
    intent: Literal[
        "query_order",
        "refund",
        "logistics",
        "product_question",
        "other",
    ] = Field(..., description="用户意图")
    # confidence 锁模型返回的范围
    confidence: float = Field(..., ge=0, le=1, description="置信度")

# IntentClassificationResult.model_validate_json(content)
# 如果模型输出不合法，Pydantic 会报错