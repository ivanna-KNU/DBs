from typing import List, Optional
from uuid import UUID
from datetime import datetime
from bson import ObjectId

from database.mongodb_connection import mongodb
from models.nosql_models import Review, ReviewCreate, ReviewUpdate, CommentCreate, ReactionUpdate


class ReviewRepositoryMongoDB:
    def __init__(self):
        self.collection_name = "reviews"

    def _get_collection(self):
        return mongodb.get_collection(self.collection_name)

    async def create_review(self, review_data: ReviewCreate) -> Review:
        collection = self._get_collection()
        review_dict = review_data.model_dump()
        review_dict["reactions"] = {"likes": 0, "dislikes": 0}
        review_dict["comments"] = []
        review_dict["created_at"] = datetime.utcnow()
        review_dict["updated_at"] = datetime.utcnow()

        result = await collection.insert_one(review_dict)
        created_review = await collection.find_one({"_id": result.inserted_id})
        if created_review:
            created_review["_id"] = str(created_review["_id"])
        return Review(**created_review)

    async def get_review_by_id(self, review_id: UUID) -> Optional[Review]:
        collection = self._get_collection()
        review = await collection.find_one({"review_id": str(review_id)})
        if review:
            if "_id" in review:
                review["_id"] = str(review["_id"])
            if "customer_id" in review and isinstance(review["customer_id"], str):
                review["customer_id"] = UUID(review["customer_id"])
            if "order_id" in review and isinstance(review["order_id"], str):
                review["order_id"] = UUID(review["order_id"]) if review["order_id"] else None
            if "review_id" in review and isinstance(review["review_id"], str):
                review["review_id"] = UUID(review["review_id"])
            if "comments" in review:
                for comment in review["comments"]:
                    if "id" in comment and isinstance(comment["id"], str):
                        comment["id"] = UUID(comment["id"])
                    if "user_id" in comment and isinstance(comment["user_id"], str):
                        comment["user_id"] = UUID(comment["user_id"])
            return Review(**review)
        return None

    async def get_reviews_by_customer(self, customer_id: UUID) -> List[Review]:
        collection = self._get_collection()
        cursor = collection.find({"customer_id": str(customer_id)})
        reviews = await cursor.to_list(length=100)
        result = []
        for review in reviews:
            if "_id" in review:
                review["_id"] = str(review["_id"])
            if "customer_id" in review and isinstance(review["customer_id"], str):
                review["customer_id"] = UUID(review["customer_id"])
            if "order_id" in review and isinstance(review["order_id"], str):
                review["order_id"] = UUID(review["order_id"]) if review["order_id"] else None
            if "review_id" in review and isinstance(review["review_id"], str):
                review["review_id"] = UUID(review["review_id"])
            if "comments" in review:
                for comment in review["comments"]:
                    if "id" in comment and isinstance(comment["id"], str):
                        comment["id"] = UUID(comment["id"])
                    if "user_id" in comment and isinstance(comment["user_id"], str):
                        comment["user_id"] = UUID(comment["user_id"])
            result.append(Review(**review))
        return result

    async def get_reviews_by_order(self, order_id: UUID) -> List[Review]:
        collection = self._get_collection()
        cursor = collection.find({"order_id": str(order_id)})
        reviews = await cursor.to_list(length=100)
        result = []
        for review in reviews:
            if "_id" in review:
                review["_id"] = str(review["_id"])
            result.append(Review(**review))
        return result

    async def get_reviews_by_tags(self, tags: List[str]) -> List[Review]:
        collection = self._get_collection()
        cursor = collection.find({"tags": {"$in": tags}})
        reviews = await cursor.to_list(length=100)
        result = []
        for review in reviews:
            if "_id" in review:
                review["_id"] = str(review["_id"])
            result.append(Review(**review))
        return result

    async def get_reviews_by_rating(self, min_rating: int = 1, max_rating: int = 5) -> List[Review]:
        collection = self._get_collection()
        cursor = collection.find({
            "rating": {"$gte": min_rating, "$lte": max_rating}
        })
        reviews = await cursor.to_list(length=100)
        result = []
        for review in reviews:
            if "_id" in review:
                review["_id"] = str(review["_id"])
            result.append(Review(**review))
        return result

    async def update_review(self, review_id: UUID, update_data: ReviewUpdate) -> Optional[Review]:
        collection = self._get_collection()
        update_dict = update_data.model_dump(exclude_none=True)
        update_dict["updated_at"] = datetime.utcnow()

        result = await collection.update_one(
            {"review_id": str(review_id)},
            {"$set": update_dict}
        )

        if result.modified_count > 0:
            return await self.get_review_by_id(review_id)
        return None

    async def add_comment(self, review_id: UUID, comment_data: CommentCreate) -> Optional[Review]:
        collection = self._get_collection()
        from uuid import uuid4

        comment = {
            "id": str(uuid4()),
            "user_id": str(comment_data.user_id),
            "text": comment_data.text,
            "created_at": datetime.utcnow(),
            "reactions": {"likes": 0, "dislikes": 0}
        }

        result = await collection.update_one(
            {"review_id": str(review_id)},
            {
                "$push": {"comments": comment},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )

        if result.modified_count > 0:
            return await self.get_review_by_id(review_id)
        return None

    async def update_reactions(self, review_id: UUID, reactions: ReactionUpdate) -> Optional[Review]:
        collection = self._get_collection()
        update_dict = {}

        if reactions.likes is not None:
            update_dict["reactions.likes"] = reactions.likes
        if reactions.dislikes is not None:
            update_dict["reactions.dislikes"] = reactions.dislikes

        if update_dict:
            update_dict["updated_at"] = datetime.utcnow()
            result = await collection.update_one(
                {"review_id": str(review_id)},
                {"$set": update_dict}
            )

            if result.modified_count > 0:
                return await self.get_review_by_id(review_id)
        return None

    async def increment_reaction(self, review_id: UUID, reaction_type: str) -> Optional[Review]:
        collection = self._get_collection()
        field = f"reactions.{reaction_type}"

        result = await collection.update_one(
            {"review_id": str(review_id)},
            {
                "$inc": {field: 1},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )

        if result.modified_count > 0:
            return await self.get_review_by_id(review_id)
        return None

    async def delete_review(self, review_id: UUID) -> bool:
        collection = self._get_collection()
        result = await collection.delete_one({"review_id": str(review_id)})
        return result.deleted_count > 0

    async def get_all_reviews(self, limit: int = 100, skip: int = 0) -> List[Review]:
        collection = self._get_collection()
        cursor = collection.find().skip(skip).limit(limit).sort("created_at", -1)
        reviews = await cursor.to_list(length=limit)
        result = []
        for review in reviews:
            if "_id" in review:
                review["_id"] = str(review["_id"])
            if "customer_id" in review and isinstance(review["customer_id"], str):
                review["customer_id"] = UUID(review["customer_id"])
            if "order_id" in review and isinstance(review["order_id"], str):
                review["order_id"] = UUID(review["order_id"]) if review["order_id"] else None
            if "review_id" in review and isinstance(review["review_id"], str):
                review["review_id"] = UUID(review["review_id"])
            if "comments" in review:
                for comment in review["comments"]:
                    if "id" in comment and isinstance(comment["id"], str):
                        comment["id"] = UUID(comment["id"])
                    if "user_id" in comment and isinstance(comment["user_id"], str):
                        comment["user_id"] = UUID(comment["user_id"])
            result.append(Review(**review))
        return result

