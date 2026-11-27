from app.schemas.response import ApiResponse
from app.service.prompt_service import prompt_service

def main(prompt_id:str, version:str) -> ApiResponse[dict]:
    prompt =  prompt_service.get_prompt(prompt_id, version)
    return ApiResponse[dict](
        data=prompt.model_dump()
    )

if __name__ == "__main__":
    result = main("rag_qa", "v1")
    print(result.model_dump())
