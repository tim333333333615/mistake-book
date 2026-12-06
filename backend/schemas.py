"""请求 / 响应模型：决定 API 收什么、返回什么。

Pydantic v2 会在这里做基础校验，例如密码长度、必填字段。
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MistakeBase(BaseModel):
    subject: str = Field(min_length=1, max_length=50)
    topic: str | None = Field(default=None, max_length=100)
    question: str = Field(min_length=1)
    wrong_answer: str | None = None
    correct_answer: str | None = None
    note: str | None = None
    tags: list[str] = Field(default_factory=list)


class MistakeCreate(MistakeBase):
    pass


class MistakeUpdate(BaseModel):
    """部分更新：只传想改的字段。"""

    subject: str | None = Field(default=None, min_length=1, max_length=50)
    topic: str | None = Field(default=None, max_length=100)
    question: str | None = Field(default=None, min_length=1)
    wrong_answer: str | None = None
    correct_answer: str | None = None
    note: str | None = None
    tags: list[str] | None = None


class MistakeOut(MistakeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime
