"""错题的增删改查。

所有接口都要求登录，且只能操作自己的数据（按 owner_id 过滤）。
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select, text
from sqlalchemy.orm import Session

from database import get_db
from deps import get_current_user
from models import Mistake, User
from schemas import MistakeCreate, MistakeOut, MistakeUpdate

router = APIRouter(prefix="/api/mistakes", tags=["错题"])


def _get_own_mistake(mistake_id: int, db: Session, user: User) -> Mistake:
    """取一条属于当前用户的错题；不存在或不属于自己都按 404 处理。"""
    mistake = db.get(Mistake, mistake_id)
    if mistake is None or mistake.owner_id != user.id:
        raise HTTPException(status_code=404, detail="错题不存在")
    return mistake


@router.get("", response_model=list[MistakeOut])
def list_mistakes(
    subject: str | None = Query(default=None, description="按科目精确筛选"),
    keyword: str | None = Query(default=None, description="按科目/题目/知识点/标签模糊搜索"),
    weekday: int | None = Query(
        default=None, ge=1, le=7, description="按星期几筛选：1=周一 … 7=周日（北京时间）"
    ),
    day: str | None = Query(
        default=None,
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="按日期筛选，如 2026-12-07（北京时间）",
    ),
    start: str | None = Query(
        default=None,
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="起始日期（含），配合 end 使用",
    ),
    end: str | None = Query(
        default=None,
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        description="结束日期（含），配合 start 使用",
    ),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = (
        select(Mistake)
        .where(Mistake.owner_id == user.id)
        .order_by(Mistake.created_at.desc())
    )

    dialect = db.get_bind().dialect.name

    if subject:
        stmt = stmt.where(Mistake.subject == subject)

    if keyword:
        pattern = f"%{keyword}%"
        if dialect == "postgresql":
            # Postgres：jsonb 数组展开成文本后逐项匹配
            tag_match = text(
                "EXISTS (SELECT 1 FROM jsonb_array_elements_text("
                "mistakes.tags::jsonb) AS t(value) WHERE value LIKE :kw)"
            ).bindparams(kw=pattern)
        else:
            # SQLite：json_each 展开后再匹配
            tag_match = text(
                "EXISTS (SELECT 1 FROM json_each(mistakes.tags) "
                "WHERE json_each.value LIKE :kw)"
            ).bindparams(kw=pattern)
        stmt = stmt.where(
            or_(
                Mistake.subject.ilike(pattern),
                Mistake.question.ilike(pattern),
                Mistake.topic.ilike(pattern),
                tag_match,
            )
        )

    # 按星期几筛选（北京时间，1=周一 … 7=周日）
    if weekday is not None:
        if dialect == "postgresql":
            condition = text(
                "EXTRACT(ISODOW FROM "
                "(mistakes.created_at AT TIME ZONE 'Asia/Shanghai')) = :wd"
            ).bindparams(wd=weekday)
        else:
            condition = text(
                "((cast(strftime('%w', datetime(mistakes.created_at, '+8 hours')) "
                "as integer) + 6) % 7) + 1 = :wd"
            ).bindparams(wd=weekday)
        stmt = stmt.where(condition)

    # 按日期筛选（北京时间）
    if day is not None:
        if dialect == "postgresql":
            condition = text(
                "(mistakes.created_at AT TIME ZONE 'Asia/Shanghai')::date "
                "= CAST(:day AS date)"
            ).bindparams(day=day)
        else:
            condition = text(
                "date(datetime(mistakes.created_at, '+8 hours')) = :day"
            ).bindparams(day=day)
        stmt = stmt.where(condition)

    if start is not None:
        if dialect == "postgresql":
            condition = text(
                "(mistakes.created_at AT TIME ZONE 'Asia/Shanghai')::date "
                ">= CAST(:start AS date)"
            ).bindparams(start=start)
        else:
            condition = text(
                "date(datetime(mistakes.created_at, '+8 hours')) >= :start"
            ).bindparams(start=start)
        stmt = stmt.where(condition)

    if end is not None:
        if dialect == "postgresql":
            condition = text(
                "(mistakes.created_at AT TIME ZONE 'Asia/Shanghai')::date "
                "<= CAST(:end AS date)"
            ).bindparams(end=end)
        else:
            condition = text(
                "date(datetime(mistakes.created_at, '+8 hours')) <= :end"
            ).bindparams(end=end)
        stmt = stmt.where(condition)

    return db.scalars(stmt).all()


@router.post("", response_model=MistakeOut, status_code=status.HTTP_201_CREATED)
def create_mistake(
    payload: MistakeCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    mistake = Mistake(owner_id=user.id, **payload.model_dump())
    db.add(mistake)
    db.commit()
    db.refresh(mistake)
    return mistake


@router.get("/{mistake_id}", response_model=MistakeOut)
def get_mistake(
    mistake_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _get_own_mistake(mistake_id, db, user)


@router.put("/{mistake_id}", response_model=MistakeOut)
def update_mistake(
    mistake_id: int,
    payload: MistakeUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    mistake = _get_own_mistake(mistake_id, db, user)

    # exclude_unset：只更新请求里真正传了的字段
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(mistake, field, value)

    db.commit()
    db.refresh(mistake)
    return mistake


@router.delete("/{mistake_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mistake(
    mistake_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    mistake = _get_own_mistake(mistake_id, db, user)
    db.delete(mistake)
    db.commit()
