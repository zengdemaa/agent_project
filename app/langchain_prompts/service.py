from langchain_core.messages import BaseMessage
from langchain_core.prompt_values import ChatPromptValue

from app.langchain_prompts.registry import (
    LangChainPromptDefinition,
    langchain_prompt_registry,
)
from app.prompts.base import PromptScenario


# get_by_prompt_id和get_by_scenario返回的是ChatPromptValue

class LangChainPromptService:
    # 根据 prompt_id + version 取出提示词定义对象 LangChainPromptDefinition
    # 查询注册库
    def get_by_prompt_id(
        self,
        prompt_id: str,
        version: str = "v1",
    ) -> LangChainPromptDefinition:
        return langchain_prompt_registry.get_by_prompt_id(
            prompt_id=prompt_id,
            version=version,
        )

    def get_by_scenario(
        self,
        scenario: PromptScenario,
        version: str = "v1",
    ) -> LangChainPromptDefinition:
        return langchain_prompt_registry.get_by_scenario(
            scenario=scenario,
            version=version,
        )
    # 拿到定义对象再把变量variables填进模板
    # 返回 ChatPromptValue（LangChain 封装好的提示词值对象，里面包含 messages）
    # 加载模板 + 填充变量，产出 prompt value
    def render_by_prompt_id(
        self,
        prompt_id: str,
        variables: dict,
        version: str = "v1",
    ) -> ChatPromptValue:
        definition = self.get_by_prompt_id(
            prompt_id=prompt_id,
            version=version,
        )

        return definition.prompt.invoke(variables)
    # 最终对外输出模型直接能喂的消息数组
    def render_messages_by_prompt_id(
        self,
        prompt_id: str,
        variables: dict,
        version: str = "v1",
    ) -> list[BaseMessage]:
        prompt_value = self.render_by_prompt_id(
            prompt_id=prompt_id,
            variables=variables,
            version=version,
        )

        return prompt_value.messages

    def render_by_scenario(
        self,
        scenario: PromptScenario,
        variables: dict,
        version: str = "v1",
    ) -> ChatPromptValue:
        definition = self.get_by_scenario(
            scenario=scenario,
            version=version,
        )

        return definition.prompt.invoke(variables)

    def render_messages_by_scenario(
        self,
        scenario: PromptScenario,
        variables: dict,
        version: str = "v1",
    ) -> list[BaseMessage]:
        prompt_value = self.render_by_scenario(
            scenario=scenario,
            variables=variables,
            version=version,
        )

        return prompt_value.messages

    def list_prompts(self) -> list[dict]:
        return [
            {
                "prompt_id": definition.prompt_id,
                "name": definition.name,
                "scenario": definition.scenario.value,
                "version": definition.version,
                "description": definition.description,
                "enabled": definition.enabled,
                "input_variables": definition.prompt.input_variables,
                "optional_variables": definition.prompt.optional_variables,
                "metadata": definition.prompt.metadata,
                "tags": definition.prompt.tags,
            }
            for definition in langchain_prompt_registry.list()
        ]


langchain_prompt_service = LangChainPromptService()