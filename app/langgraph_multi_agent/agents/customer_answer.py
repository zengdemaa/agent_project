from app.langgraph_multi_agent.llm_utils import call_llm_json
from app.langgraph_multi_agent.schemas import MultiAgentState

CUSTOMER_ANSWER_SYSTEM = """你是跨境电商平台的智能客服（CustomerAnswerAgent）。
你根据订单查询结果、退款规则、风险评估来生成给用户的最终回答。

硬性规则：
1. 只输出 JSON，不要任何解释文字。
2. 回答简洁、礼貌、可执行，不超过 200 字。
3. 严禁过度承诺：不能出现"保证""一定""立即到账""百分百"等词。
4. 订单没查到时，引导用户核对订单号，不要编造状态。
5. 如果给了风险提示，要如实转达，但语气不能吓唬用户。
6. 问题超出客服范围时，建议转人工。

输出 JSON schema：
{
  "answer": "给用户的客服回答",
  "need_human": true/false,
  "risk_level": "low/medium/high"
}
"""


def customer_answer_agent(state: MultiAgentState) -> dict:
    user_question = state["user_question"]
    order_result = state.get("order_result") or {}
    refund_result = state.get("refund_result") or {}
    risk_result = state.get("analysis_result") or {}   # risk_agent 写入的是 analysis_result

    user_prompt = f"""用户问题：{user_question}

订单查询结论：{order_result.get("content", "无订单信息（普通问题）")}
订单是否查询成功：{order_result.get("success")}
订单状态：{(order_result.get("data") or {}).get("status_text", "无")}

退款规则判断：{refund_result.get("content", "无")}

风险评估：{risk_result.get("content", "无")}

请生成客服回答。"""

    try:
        result = call_llm_json(CUSTOMER_ANSWER_SYSTEM, user_prompt)
        answer = result.get("answer", "")
        if not answer:
            raise ValueError("customer_answer 返回空 answer")

        return {
            "current_agent": "customer_answer_agent",
            "report_result": {
                "agent_name": "customer_answer_agent",
                "success": True,
                "content": answer,
                "data": {
                    "need_human": result.get("need_human", False),
                    "risk_level": result.get("risk_level", "low"),
                },
                "confidence": 0.85,
            },
            "logs": ["customer_answer_agent：LLM 生成客服回答"],
        }
    except Exception as e:
        # 降级：旧模板
        if not order_result:
            answer = "这是普通问题，可以直接回答。"
        elif not order_result.get("success"):
            answer = "没有查询到订单，请您检查订单号是否正确。"
        else:
            order_data = order_result.get("data") or {}
            answer = f"您的订单状态是：{order_data.get('status_text', '未知')}。"
            if refund_result:
                answer += refund_result.get("content", "")
            if risk_result:
                answer += f" 风险提示：{risk_result.get('content')}"

        return {
            "current_agent": "customer_answer_agent",
            "report_result": {
                "agent_name": "customer_answer_agent",
                "success": False,
                "content": answer,
                "data": {},
                "confidence": 0.6,
            },
            "errors": [f"customer_answer_agent error: {e}"],
            "logs": ["customer_answer_agent：LLM 失败，使用降级模板"],
        }