from app.prompts.base import (
    PromptMessageTemplate,
    PromptRole,
    PromptScenario,
    PromptTemplate,
)


ORDER_INTENT_PROMPT_V1 = PromptTemplate(
    prompt_id="order_intent",
    name="订单意图识别",
    scenario=PromptScenario.GENERAL_CHAT,  # 复用；调用时按 prompt_id 取
    version="v1",
    description="识别用户订单相关意图，输出严格 JSON。",
    required_variables=["user_question"],
    messages=[
        PromptMessageTemplate(
            role=PromptRole.SYSTEM,
            template=(
                "你是一个订单意图识别器。\n"
                "请判断用户问题属于以下哪种意图：\n"
                "- query_order：查询订单状态、订单详情\n"
                "- refund：退款、退货、售后\n"
                "- logistics：物流、快递、发货进度\n"
                "- product_question：商品相关咨询\n"
                "- other：其他或无法判断\n"
                "\n"
                "输出要求：\n"
                "1. 只输出一个 JSON 对象，不要输出 Markdown 代码块、不要输出任何解释文字。\n"
                "2. JSON 字段如下：\n"
                '   - "intent"：必须是 query_order / refund / logistics / product_question / other 之一\n'
                '   - "confidence"：0 到 1 之间的数字\n'
                "3. 不要编造用户未提供的信息。\n"
                "\n"
                "输出示例：\n"
                '{"intent": "logistics", "confidence": 0.9}'
            ),
        ),
        PromptMessageTemplate(
            role=PromptRole.USER,
            template="用户问题：\n{user_question}",
        ),
    ],
)