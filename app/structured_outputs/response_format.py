from pydantic import BaseModel

# 适合支持 JSON Mode 的模型
def build_json_object_response_format() -> dict:
    return {
        "type": "json_object",
    }

# 适合支持 JSON Schema Structured Outputs 的模型
def build_json_schema_response_format(
    schema: type[BaseModel],
    name: str,
    strict: bool = True,
) -> dict:
    return {
        "type": "json_schema",
        "json_schema": {
            "name": name,
            "strict": strict,
            "schema": schema.model_json_schema(),
        },
    }