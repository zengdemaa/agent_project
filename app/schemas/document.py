from pydantic import BaseModel, Field
from typing import Literal

class DocumentParseRequest(BaseModel):
    filename: str = Field(..., description="文件名")
    file_url: str = Field(..., description="文件的 OSS/S3 下载地址")

class DocumentParseResponse(BaseModel):
    task_id: str
    status: Literal["pending", "running", "success", "failed"]