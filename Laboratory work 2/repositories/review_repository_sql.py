from typing import List, Optional
from uuid import UUID
import asyncpg
from repositories.base import BaseRepository
from models.sql_models import (
    ReviewSQL, ReviewCreateSQL, ReviewFullSQL,
    CommentCreateSQL, ReactionCreateSQL, TagCreateSQL
)


class ReviewRepositorySQL(BaseRepository):
    async def create_review(self, review_data: ReviewCreateSQL) -> UUID:
        query = """
            INSERT INTO reviews (customer_id, order_id, rating, comment)
            VALUES ($1, $2, $3, $4)
            RETURNING id
        """
        return await self.fetch_value(
            query,
            review_data.customer_id,
            review_data.order_id,
            review_data.rating,
            review_data.comment
        )

    async def get_review_by_id(self, review_id: UUID) -> Optional[asyncpg.Record]:
        query = """
            SELECT * FROM reviews
            WHERE id = $1 AND deleted_at IS NULL
        """
        return await self.fetch_one(query, review_id)

    async def get_review_full(self, review_id: UUID) -> Optional[ReviewFullSQL]:
        result = await self.call_function('fn_get_review_full', review_id, return_table=True)
        if result and len(result) > 0:
            row = result[0]
            return ReviewFullSQL(
                review_id=row['review_id'],
                customer_id=row['customer_id'],
                order_id=row['order_id'],
                rating=row['rating'],
                comment=row['comment'],
                created_at=row['created_at'],
                updated_at=row['updated_at'],
                likes_count=row['likes_count'] or 0,
                dislikes_count=row['dislikes_count'] or 0,
                tags=row['tags'] or [],
                comments=row['comments'] or []
            )
        return None

    async def get_reviews_by_customer(self, customer_id: UUID) -> List[asyncpg.Record]:
        query = """
            SELECT * FROM v_review_summary
            WHERE customer_id = $1
            ORDER BY created_at DESC
        """
        return await self.fetch_all(query, customer_id)

    async def get_reviews_by_order(self, order_id: UUID) -> List[asyncpg.Record]:
        query = """
            SELECT * FROM v_review_summary
            WHERE order_id = $1
            ORDER BY created_at DESC
        """
        return await self.fetch_all(query, order_id)

    async def get_reviews_by_tags(self, tags: List[str]) -> List[asyncpg.Record]:
        query = """
            SELECT DISTINCT r.* FROM v_review_summary r
            INNER JOIN review_tags rt ON r.id = rt.review_id
            WHERE rt.tag = ANY($1::VARCHAR[])
            ORDER BY r.created_at DESC
        """
        return await self.fetch_all(query, tags)

    async def get_reviews_by_rating(self, min_rating: int = 1, max_rating: int = 5) -> List[asyncpg.Record]:
        query = """
            SELECT * FROM v_review_summary
            WHERE rating >= $1 AND rating <= $2
            ORDER BY created_at DESC
        """
        return await self.fetch_all(query, min_rating, max_rating)

    async def update_review(self, review_id: UUID, review_data: ReviewCreateSQL) -> bool:
        query = """
            UPDATE reviews
            SET comment = COALESCE($2, comment),
                rating = COALESCE($3, rating),
                updated_at = CURRENT_TIMESTAMP
            WHERE id = $1 AND deleted_at IS NULL
        """
        result = await self.execute(
            query,
            review_id,
            review_data.comment,
            review_data.rating
        )
        return 'UPDATE' in result

    async def add_comment(self, review_id: UUID, comment_data: CommentCreateSQL) -> UUID:
        return await self.call_procedure(
            'sp_add_review_comment',
            review_id,
            comment_data.user_id,
            comment_data.text
        )

    async def add_reaction(self, review_id: UUID, reaction_data: ReactionCreateSQL) -> UUID:
        return await self.call_procedure(
            'sp_add_review_reaction',
            review_id,
            reaction_data.user_id,
            reaction_data.reaction_type
        )

    async def increment_reaction(self, review_id: UUID, reaction_type: str, user_id: UUID) -> UUID:
        return await self.add_reaction(
            review_id,
            ReactionCreateSQL(user_id=user_id, reaction_type=reaction_type)
        )

    async def add_tag(self, review_id: UUID, tag_data: TagCreateSQL) -> UUID:
        return await self.call_procedure(
            'sp_add_review_tag',
            review_id,
            tag_data.tag
        )

    async def get_review_comments(self, review_id: UUID) -> List[asyncpg.Record]:
        query = """
            SELECT rc.*,
                   COUNT(DISTINCT CASE WHEN cr.reaction_type = 'like' THEN cr.id END) AS likes,
                   COUNT(DISTINCT CASE WHEN cr.reaction_type = 'dislike' THEN cr.id END) AS dislikes
            FROM review_comments rc
            LEFT JOIN comment_reactions cr ON rc.id = cr.comment_id
            WHERE rc.review_id = $1
            GROUP BY rc.id
            ORDER BY rc.created_at ASC
        """
        return await self.fetch_all(query, review_id)

    async def delete_review(self, review_id: UUID) -> bool:
        query = """
            UPDATE reviews
            SET deleted_at = CURRENT_TIMESTAMP
            WHERE id = $1 AND deleted_at IS NULL
        """
        result = await self.execute(query, review_id)
        return 'UPDATE' in result

    async def get_all_reviews(self, limit: int = 100, offset: int = 0) -> List[asyncpg.Record]:
        query = """
            SELECT * FROM v_review_summary
            ORDER BY created_at DESC
            LIMIT $1 OFFSET $2
        """
        return await self.fetch_all(query, limit, offset)

