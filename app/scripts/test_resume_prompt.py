from app.prompts.base import PromptScenario
from app.service.prompt_service import prompt_service


TEST_CASES = [
    {
        "name": "前端岗位-常规简历",
        "target_position": "高级前端工程师（React / TypeScript）",
        "resume_text": (
            "张三，前端开发，3 年经验。\n"
            "负责公司官网开发，使用 React。\n"
            "参与后台管理系统，写了些页面。\n"
            "熟悉 JavaScript、HTML、CSS。"
        ),
    },
    {
        "name": "前端岗位-项目经历模糊",
        "target_position": "前端工程师（Vue3 / 小程序）",
        "resume_text": (
            "李四，前端。\n"
            "做过电商小程序。\n"
            "会 Vue。\n"
            "沟通能力强。"
        ),
    },
    {
        "name": "信息不足-几乎空简历",
        "target_position": "前端开发实习生",
        "resume_text": "王五，计算机专业，想找前端实习。",
    },
]


def main():
    for case in TEST_CASES:
        print("测试用例：", case["name"])

        # 简历 prompt 复用了 GENERAL_CHAT 场景，按 scenario 取会和
        # GENERAL_CHAT_PROMPT_V1 撞车，所以这里按 prompt_id 精确取
        messages = prompt_service.render_by_prompt_id(
            prompt_id="resume_optimize",
            version="v1",
            variables={
                "target_position": case["target_position"],
                "resume_text": case["resume_text"],
            },
        )

        for message in messages:
            print("role:", message.role.value)
            print(message.content[:500])
            print()

        print("=" * 80)


if __name__ == "__main__":
    main()