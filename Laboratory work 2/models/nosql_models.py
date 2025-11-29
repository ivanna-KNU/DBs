from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime
from uuid import UUID
from bson import ObjectId


class ReviewComment(BaseModel):
    id: UUID
    user_id: UUID
    text: str
    created_at: datetime
    reactions: dict[str, Any] = Field(default_factory=lambda: {"likes": 0, "dislikes": 0})

    class Config:
        json_encoders = {ObjectId: str}


class ReviewReactions(BaseModel):
    likes: int = 0
    dislikes: int = 0


class ReviewCreate(BaseModel):
    review_id: UUID
    customer_id: UUID
    order_id: Optional[UUID] = None
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class ReviewUpdate(BaseModel):
    comment: Optional[str] = None
    tags: Optional[List[str]] = None
    reactions: Optional[ReviewReactions] = None


class Review(BaseModel):
    id: Optional[str] = Field(default=None, alias="_id")
    review_id: UUID
    customer_id: UUID
    order_id: Optional[UUID] = None
    rating: int
    comment: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    reactions: ReviewReactions = Field(default_factory=ReviewReactions)
    comments: List[ReviewComment] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
        arbitrary_types_allowed = True


class CommentCreate(BaseModel):
    user_id: UUID
    text: str


class ReactionUpdate(BaseModel):
    likes: Optional[int] = None
    dislikes: Optional[int] = None

