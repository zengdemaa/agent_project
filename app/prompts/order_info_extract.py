from app.prompts.base import (
    PromptMessageTemplate,
    PromptRole,
    PromptScenario,
    PromptTemplate,
)

ORDER_INFO_EXTRACT_PROMPT_V1 = PromptTemplate(
    prompt_id="order_info_extract_structured",
    name="订单信息抽取",
    scenario=PromptScenario.GENERAL_CHAT,
    version="v1",
    description="从用户对话文本抽取订单号、手机号后四位，判断是否信息齐全，输出严格JSON",
    required_variables=["user_text"],
    messages=[
        PromptMessageTemplate(
            role=PromptRole.SYSTEM,
            template=(
                "你是订单信息抽取器。\n"
                "从用户文本里面提取：订单号、手机号后四位。\n"
                "规则：\n"
                "1. 没有拿到就填 null，严禁编造信息；\n"
                "2. has_required_info：同时拿到 order_id 和 phone_last4 才为 true，否则 false；\n"
                "3. missing_fields：存放缺少的字段，只能是 order_id、phone_last4；\n"
                "\n"
                "输出要求：\n"
                "1. 只输出JSON对象，不要markdown、不要额外解释；\n"
                "2. 字段：\n"
                'order_id: 字符串或null，phone_last4: 字符串或null\n'
                'has_required_info: bool\n'
                'missing_fields: 数组，元素只能是 "order_id" / "phone_last4"\n'
                "\n"
                "示例1（信息齐全）：\n"
                '{{"order_id":"OD20261125001","phone_last4":"1234","has_required_info":true,"missing_fields":[]}}\n'
                "示例2（缺手机号）：\n"
                '{{"order_id":"OD20261125001","phone_last4":null,"has_required_info":false,"missing_fields":["phone_last4"]}}'
            ),
        ),
        PromptMessageTemplate(
            role=PromptRole.USER,
            template="用户文本：\n{user_text}",
        ),
    ],
)

