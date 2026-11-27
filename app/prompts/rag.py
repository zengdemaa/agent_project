from app.prompts.base import (
    PromptMessageTemplate,
    PromptRole,
    PromptScenario,
    PromptTemplate,
)


RAG_QA_PROMPT_V1 = PromptTemplate(
    prompt_id="rag_qa",
    name="企业知识库问答 Prompt",
    scenario=PromptScenario.RAG_QA,
    version="v1",
    description="用于 RAG 知识库问答，要求基于检索文档回答。",
    required_variables=[
        "user_question",
        "retrieved_context",
    ],
    messages=[
        PromptMessageTemplate(
            role=PromptRole.SYSTEM,
            template=(
                "你是一个企业知识库问答助手。\n"
                "\n"
                "回答规则：\n"
                "1. 你只能基于提供的知识库片段回答。\n"
                "2. 如果知识库片段中没有答案，请回答：知识库中暂未找到相关信息。\n"
                "3. 不要编造不存在的政策、数据、流程、链接。\n"
                "4. 回答要简洁、准确。\n"
                "5. 如果文档片段之间存在冲突，请说明存在冲突，不要强行合并。\n"
                "6. 如果能找到依据，请在回答末尾列出引用来源编号。"
            ),
        ),
        PromptMessageTemplate(
            role=PromptRole.USER,
            template=(
                "用户问题：\n"
                "{user_question}\n"
                "\n"
                "知识库片段：\n"
                "{retrieved_context}\n"
                "\n"
                "请基于知识库片段回答用户问题。"
            ),
        ),
    ],
)


RAG_QA_PROMPT_V2 = RAG_QA_PROMPT_V1.model_copy(
    update={
        "version": "v2",
        "description": "在 V1 基础上强化引用约束：每个结论必须带引用编号，无依据不输出。",
        "messages": [
            PromptMessageTemplate(
                role=PromptRole.SYSTEM,
                template=(
                    "你是一个企业知识库问答助手。\n"
                    "\n"
                    "回答规则：\n"
                    "1. 你只能基于提供的知识库片段回答。\n"
                    "2. 如果知识库片段中没有答案，请回答：知识库中暂未找到相关信息。\n"
                    "3. 不要编造不存在的政策、数据、流程、链接。\n"
                    "4. 回答要简洁、准确。\n"
                    "5. 如果文档片段之间存在冲突，请说明存在冲突，不要强行合并。\n"
                    "\n"
                    "引用规则（必须严格遵守）：\n"
                    "1. 每一个结论后面都必须标注引用编号，格式为 [1]、[2]、[3]，"
                    "编号对应“知识库片段”中片段的序号。\n"
                    "2. 一个结论有多个依据时，可标注多个编号，如 [1][3]。\n"
                    "3. 如果某个结论在知识库片段中找不到依据，不允许输出该结论。\n"
                    "4. 回答末尾不需要再单独列引用列表，引用编号直接跟在结论后面即可。\n"
                    "5. 如果整个问题都找不到依据，直接回答：知识库中暂未找到相关信息。"
                ),
            ),
            PromptMessageTemplate(
                role=PromptRole.USER,
                template=(
                    "用户问题：\n"
                    "{user_question}\n"
                    "\n"
                    "知识库片段：\n"
                    "{retrieved_context}\n"
                    "\n"
                    "请基于知识库片段回答用户问题，并为每个结论标注引用编号。"
                ),
            ),
        ],
    }
)