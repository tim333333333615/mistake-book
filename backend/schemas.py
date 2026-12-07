"""请求 / 响应模型：决定 API 收什么、返回什么。

Pydantic v2 会在这里做基础校验，例如密码长度、必填字段。
"""

from datetime import datetime, timedelta, timezone

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# 北京时间；数据库里存的是 UTC，返回给前端前统一转换
CST = timezone(timedelta(hours=8))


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

    @field_validator("created_at", "updated_at", mode="before")
    @classmethod
    def _to_beijing_time(cls, value):
        """数据库里是 naive UTC，输出时转成带 +08:00 的时间，前端才能正确显示。"""
        if isinstance(value, datetime):
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            return value.astimezone(CST)
        return value
