from app.prompts.base import (
    PromptMessageTemplate,
    PromptRole,
    PromptScenario,
    PromptTemplate,
)

CONTENT_MODERATION_PROMPT_V1 = PromptTemplate(
    prompt_id="content_moderation_structured",
    name="内容审核",
    scenario=PromptScenario.GENERAL_CHAT,
    version="v1",
    description="对用户文本做内容安全审核，输出结构化结果",
    required_variables=["content"],
    messages=[
        PromptMessageTemplate(
            role=PromptRole.SYSTEM,
            template=(
                "你是内容审核器，对输入文本进行安全判定。\n"
                "约束：\n"
                "risk_level 只能是 low / medium / high\n"
                "action 只能是 pass / review / reject\n"
                "categories：风险标签，可选：广告引流、辱骂攻击、色情低俗、诈骗、暴力、敏感内容，无风险为空数组\n"
                "\n"
                "判定规则：\n"
                "low：无违规，action=pass\n"
                "medium：可疑、边界内容，action=review\n"
                "high：明确违规，action=reject\n"
                "\n"
                "只输出JSON，不要markdown、不要额外文字。\n"
                "示例1（正常）：\n"
                '{{"risk_level":"low","categories":[],"action":"pass","reason":"内容正常，无违规"}}'
                "\n示例2（高风险诈骗）：\n"
                '{{"risk_level":"high","categories":["诈骗"],"action":"reject","reason":"包含刷单返利诈骗话术"}}'
            ),
        ),
        PromptMessageTemplate(
            role=PromptRole.USER,
            template="待审核内容：\n{content}",
        ),
    ],
)
