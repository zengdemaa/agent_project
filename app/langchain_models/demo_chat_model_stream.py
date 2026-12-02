from langchain_core.messages import HumanMessage, SystemMessage

from app.langchain_models.model_factory import LangChainModelFactory


async def main():
    model = LangChainModelFactory.create(
        provider="deepseek",
        model="deepseek-chat",
        temperature=0.7,
        streaming=True,
    )

    messages = [
        SystemMessage(content="你是一个专业 AI Agent 课程助教。"),
        HumanMessage(content="请用三句话解释 LangChain 的 stream。"),
    ]
    # 同步流
    # for chunk in model.stream(messages):
    # 异步流
    async for chunk in model.astream(messages):
        if chunk.content:
            print(chunk.content, end="", flush=True)



if __name__ == "__main__":
    main()