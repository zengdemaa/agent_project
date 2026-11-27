from app.service.prompt_service import prompt_service


TEST_CASES = [
    {
        "name": "有明确依据",
        "user_question": "公司年假怎么规定的？",
        "retrieved_context": (
            "[1] 员工入职满一年后，每年享有 5 天带薪年假。\n"
            "[2] 年假需提前 3 个工作日申请，经直属主管审批。"
        ),
    },
    {
        "name": "知识库无答案",
        "user_question": "公司是否提供住房补贴？",
        "retrieved_context": (
            "[1] 员工入职满一年后，每年享有 5 天带薪年假。\n"
            "[2] 年假需提前 3 个工作日申请，经直属主管审批。"
        ),
    },
    {
        "name": "片段冲突",
        "user_question": "报销审批需要几级？",
        "retrieved_context": (
            "[1] 报销需直属主管和部门负责人两级审批。\n"
            "[2] 报销仅需直属主管一级审批即可。"
        ),
    },
]


def main():
    for case in TEST_CASES:
        print("测试用例：", case["name"])
        print("=" * 80)

        for version in ("v1", "v2"):
            print(f"--- {version} ---")
            messages = prompt_service.render_by_prompt_id(
                prompt_id="rag_qa",
                version=version,
                variables={
                    "user_question": case["user_question"],
                    "retrieved_context": case["retrieved_context"],
                },
            )
            for message in messages:
                print("role:", message.role.value)
                print(message.content)
                print("-" * 60)
            print()

        print("=" * 80)
        print()


if __name__ == "__main__":
    main()