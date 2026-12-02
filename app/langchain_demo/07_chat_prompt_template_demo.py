from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from app.core.config import settings

class AnswerResult(BaseModel):
    summary: str = Field(description="简短总结")
    points: list[str] = Field(description="分点论述")
    conclusion: str = Field(description="最终结论")

# with_structured_output期望模型返回数据格式的pydantic
def create_model():
    return ChatOpenAI(
        model="deepseek-chat",
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
        temperature=0,
    ).with_structured_output(AnswerResult)

def chat_prompt_template():
    prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "你是一个专业、耐心、表达清晰的 AI 助手。\n"
            "回答要求：\n"
            "1. 优先用中文回答。\n"
            "2. 不要编造事实。\n"
            "3. 如果不确定，请明确说明不确定。\n"
            "4. 回答要结构清晰，不要啰嗦。"
        )),
        (
            "human",
            "用户问题：{user_question}",
        ),
    ])

    inputs = {"user_question": "外在重要还是内在重要？在挑选对象的时候"}
    messages = prompt.invoke(inputs)
    print("==== 渲染后的 messages ====")
    print(messages)

    model = create_model()
    chain = prompt | model
    result: AnswerResult = chain.invoke(inputs)

    print("\n==== 结构化结果 ====")
    print(result.model_dump())
    # 直接取字段
    print("summary：", result.summary)
    print("points：", result.points)
    print("conclusion：", result.conclusion)

if __name__ == "__main__":
    chat_prompt_template()