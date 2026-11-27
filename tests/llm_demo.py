import os

api_key = os.getenv("DEEPSEEK_API_KEY")

if not api_key:
    raise ValueError("本地环境变量中未找到 DEEPSEEK_API_KEY")

print(api_key)