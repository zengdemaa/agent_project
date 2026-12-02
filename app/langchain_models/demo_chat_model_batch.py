from app.langchain_models.model_factory import LangChainModelFactory


def main():
    model = LangChainModelFactory.create(
        provider="deepseek",
        model="deepseek-chat",
        temperature=0.3,
    )

    questions = [
        "什么是 LangChain？",
        "什么是 LangGraph？",
        "什么是 RAG？",
    ]
    # 批量执行
    # 需要注意
    # 模型并发限制
    # API 限流
    # 成本控制
    # 错误重试
    responses = model.batch(questions)

    for question, response in zip(questions, responses):
        print("question:", question)
        print("answer:", response.content)
        print("=" * 80)


if __name__ == "__main__":
    main()