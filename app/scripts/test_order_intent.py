from app.core.exceptions import AppException
from app.service.order_intent_service import order_intent_service


TEST_CASES = [
    {
        "name": "合法-物流",
        "raw": '{"intent": "logistics", "confidence": 0.9}',
    },
    {
        "name": "合法-退款",
        "raw": '{"intent": "refund", "confidence": 0.85}',
    },
    {
        "name": "非法意图",
        "raw": '{"intent": "cancel_order", "confidence": 0.8}',
    },
    {
        "name": "置信度越界",
        "raw": '{"intent": "refund", "confidence": 1.5}',
    },
    {
        "name": "缺少 confidence",
        "raw": '{"intent": "query_order"}',
    },
    {
        "name": "非 JSON",
        "raw": "好的，我认为这是物流问题。",
    },
]


def main():
    for case in TEST_CASES:
        print("用例：", case["name"])
        try:
            result = order_intent_service.parse_intent(case["raw"])
            print("✅ 通过：", result.model_dump(mode="json"))
        except AppException as e:
            print(f"❌ 被拦截：code={e.code}, message={e.message}")
        print("=" * 60)


if __name__ == "__main__":
    main()