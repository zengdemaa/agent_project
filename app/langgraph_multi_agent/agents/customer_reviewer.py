from app.langgraph_multi_agent.llm_utils import call_llm_json
from app.langgraph_multi_agent.schemas import MultiAgentState

CUSTOMER_REVIEWER_SYSTEM = """你是客服回答审核员（CustomerReviewerAgent）。
你只审核客服回答是否合规，不审核事实正确性（事实由上游工具保证）。

审核标准（任一不满足即不通过）：
A. 不能出现过度承诺词："保证""一定""立即到账""百分百""绝对"等。
B. 不能编造订单状态、物流单号（回答里出现的订单信息必须与"订单查询结论"一致）。
C. 语气礼貌，不能有攻击性、推诿性语言。

硬性规则：
1. 只输出 JSON，不要任何解释文字。
2. passed=true 仅当 A/B/C 全部满足。
3. issues 列出具体问题（通过则空数组）。
4. score 是 0-100 整数。

输出 JSON schema：
{
  "passed": true/false,
  "issues": ["问题1", ...],
  "score": 0-100
}
"""


def customer_reviewer_agent(state: MultiAgentState) -> dict:
    user_question = state["user_question"]
    report = (state.get("report_result") or {}).get("content", "")
    order_result = state.get("order_result") or {}
    order_content = order_result.get("content", "")

    user_prompt = f"""用户问题：{user_question}

订单查询结论（事实依据）：{order_content or "无"}

待审核客服回答：
{report}

请审核。"""

    try:
        result = call_llm_json(CUSTOMER_REVIEWER_SYSTEM, user_prompt)
        passed = bool(result.get("passed"))
        issues = result.get("issues", [])

        return {
            "current_agent": "customer_reviewer_agent",
            "review_result": {
                "agent_name": "customer_reviewer_agent",
                "success": passed,
                "content": "审核通过" if passed else f"审核不通过：{issues}",
                "data": {
                    "passed": passed,
                    "issues": issues,
                    "score": result.get("score", 0),
                },
                "confidence": 0.9,
            },
            "logs": [f"customer_reviewer_agent：{'通过' if passed else '不通过'}"],
        }
    except Exception as e:
        risky_words = ["保证", "一定", "立即到账"]
        has_risky = any(w in report for w in risky_words)
        passed = not has_risky

        return {
            "current_agent": "customer_reviewer_agent",
            "review_result": {
                "agent_name": "customer_reviewer_agent",
                "success": passed,
                "content": "审核通过（降级规则）" if passed else "审核不通过：含过度承诺（降级规则）",
                "data": {"passed": passed, "issues": [], "score": 60 if passed else 40},
                "confidence": 0.6,
            },
            "errors": [f"customer_reviewer_agent error: {e}"],
            "logs": ["customer_reviewer_agent：LLM 失败，使用降级规则"],
        }