from fastapi import APIRouter

from app.schemas.response import ApiResponse
from app.service.prompt_service import prompt_service

router = APIRouter()


@router.get("/prompts", response_model=ApiResponse[list[dict]])
async def list_prompts() -> ApiResponse[list[dict]]:
    prompts = prompt_service.list_prompts()

    return ApiResponse[list[dict]](
        data=[
            {
                "prompt_id": prompt.prompt_id,
                "name": prompt.name,
                "scenario": prompt.scenario.value,
                "version": prompt.version,
                "description": prompt.description,
                "required_variables": prompt.required_variables,
            }
            for prompt in prompts
        ]
    )

@router.get("/prompts/{prompt_id}", response_model=ApiResponse[dict])
async def get_prompt_detail(
    prompt_id: str,
    version: str = "v1",
):
    prompt = prompt_service.get_prompt(prompt_id, version)

    return ApiResponse[dict](
        data=prompt.model_dump()
    )