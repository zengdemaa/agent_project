import json

from pydantic import ValidationError

from app.core.exceptions import AppException
from app.schemas.prompt import IntentClassificationResult


class OrderIntentService:
    def parse_intent(self, raw_output: str) -> IntentClassificationResult:
        """把模型原始输出解析成 IntentClassificationResult，失败抛 AppException。"""
        try:
            data = json.loads(raw_output)
        except json.JSONDecodeError as e:
            raise AppException(
                code=40001,
                message=f"模型输出不是合法 JSON：{e}",
            ) from e

        try:
            return IntentClassificationResult.model_validate(data)
        except ValidationError as e:
            raise AppException(
                code=40002,
                message=f"模型输出字段校验失败：{e.errors()}",
            ) from e


order_intent_service = OrderIntentService()