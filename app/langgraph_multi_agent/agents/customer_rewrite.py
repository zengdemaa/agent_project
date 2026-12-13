from app.langgraph_multi_agent.llm_utils import call_llm_json
from app.langgraph_multi_agent.schemas import MultiAgentState

CUSTOMER_REWRITE_SYSTEM = """你是客服回答改写员（CustomerRewriteAgent）。
你根据审核意见，把不合格的客服回答改写成合规版本。

硬性规则：
1. 只输出 JSON，不要任何解释文字。
2. 保留原回答的核心信息和意图，只修正审核指出的问题。
3. 删除所有过度承诺词，改为保守表述（如"通常""一般""以实际为准"）。
4. 不要新增原回答没有的事实（如订单号、物流单号）。
5. 改写后仍不超过 200 字。

输出 JSON schema：
{
  "answer": "改写后的客服回答",
  "changes": ["改动1", "改动2"]
}
"""


def customer_rewrite_agent(state: MultiAgentState) -> dict:
    user_question = state["user_question"]
    report = (state.get("report_result") or {}).get("content", "")
    review = state.get("review_result") or {}
    issues = (review.get("data") or {}).get("issues", [])
    review_content = review.get("content", "")

    user_prompt = f"""用户问题：{user_question}

原客服回答：
{report}

审核意见：{review_content}
具体问题：{issues}

请改写。"""

    try:
        result = call_llm_json(CUSTOMER_REWRITE_SYSTEM, user_prompt)
        answer = result.get("answer", "")
        if not answer:
            raise ValueError("customer_rewrite 返回空 answer")

        return {
            "current_agent": "customer_rewrite_agent",
            "retry_count": state["retry_count"] + 1,
            "report_result": {
                "agent_name": "customer_rewrite_agent",
                "success": True,
                "content": answer,
                "data": {"changes": result.get("changes", [])},
                "confidence": 0.88,
            },
            "logs": ["customer_rewrite_agent：LLM 改写回答"],
        }
    except Exception as e:
        # 降级：旧 replace 规则
        rewritten = (
            report
            .replace("保证", "通常")
            .replace("一定", "一般")
            .replace("立即到账", "以实际到账时间为准")
        )
        return {
            "current_agent": "customer_rewrite_agent",
            "retry_count": state["retry_count"] + 1,
            "report_result": {
                "agent_name": "customer_rewrite_agent",
                "success": False,
                "content": rewritten,
                "data": {},
                "confidence": 0.6,
            },
            "errors": [f"customer_rewrite_agent error: {e}"],
            "logs": ["customer_rewrite_agent：LLM 失败，使用降级 replace"],
        }