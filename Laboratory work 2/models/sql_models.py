from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class ReviewCommentSQL(BaseModel):
    id: UUID
    review_id: UUID
    user_id: UUID
    text: str
    created_at: datetime
    updated_at: datetime


class ReviewReactionSQL(BaseModel):
    id: UUID
    review_id: UUID
    user_id: Optional[UUID]
    reaction_type: str
    created_at: datetime


class ReviewTagSQL(BaseModel):
    id: UUID
    review_id: UUID
    tag: str
    created_at: datetime


class ReviewCreateSQL(BaseModel):
    customer_id: UUID
    order_id: Optional[UUID] = None
    rating: int
    comment: Optional[str] = None


class ReviewSQL(BaseModel):
    id: UUID
    customer_id: UUID
    order_id: Optional[UUID]
    rating: int
    comment: Optional[str]
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None


class ReviewFullSQL(BaseModel):
    review_id: UUID
    customer_id: UUID
    order_id: Optional[UUID]
    rating: int
    comment: Optional[str]
    created_at: datetime
    updated_at: datetime
    likes_count: int
    dislikes_count: int
    tags: List[str]
    comments: List[dict]


class CommentCreateSQL(BaseModel):
    user_id: UUID
    text: str


class ReactionCreateSQL(BaseModel):
    user_id: UUID
    reaction_type: str


class TagCreateSQL(BaseModel):
    tag: str

