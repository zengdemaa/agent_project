from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def main():
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "你是一个专业 AI Agent 课程助教。",
        ),
        # 插入历史消息
        MessagesPlaceholder(
            variable_name="history",
            # 表示历史消息可传可不传
            optional=True,
            # 限制历史消息数量
            n_messages=6,
        ),
        (
            "human",
            "{user_question}",
        ),
    ])

    history = [
        HumanMessage(content="什么是 AI Agent？"),
        AIMessage(content="AI Agent 是可以理解目标、规划步骤并调用工具的智能体。"),
    ]

    # prompt_value有一个messages
    prompt_value = prompt.invoke({
        "history": history,
        "user_question": "那 LangChain 和 AI Agent 有什么关系？",
    })

    for message in prompt_value.messages:
        print(message.type, ":", message.content)
        print("-" * 80)


if __name__ == "__main__":
    main()