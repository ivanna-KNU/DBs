import asyncio
from uuid import uuid4
from datetime import datetime

from database.postgres_connection import db
from database.mongodb_connection import mongodb
from database.redis_connection import redis_client
from repositories.review_repository_mongodb import ReviewRepositoryMongoDB
from repositories.menu_repository_sql import MenuRepositorySQL
from repositories.menu_cache_redis import MenuCacheRedis
from models.nosql_models import ReviewCreate, CommentCreate


async def seed_mongodb_reviews():
    print("Seeding MongoDB with reviews...")
    review_repo = ReviewRepositoryMongoDB()

    customer_ids = [uuid4() for _ in range(5)]
    order_ids = [uuid4() for _ in range(10)]
    user_ids = [uuid4() for _ in range(3)]

    reviews_created = []
    for i in range(20):
        review_data = ReviewCreate(
            review_id=uuid4(),
            customer_id=customer_ids[i % len(customer_ids)],
            order_id=order_ids[i % len(order_ids)],
            rating=(i % 5) + 1,
            comment=f"Test review {i+1}. {'Great food!' if i % 2 == 0 else 'Good service!'}",
            tags=[f"tag{i % 3}", f"category{i % 2}"]
        )
        review = await review_repo.create_review(review_data)
        reviews_created.append(review)

        if i % 3 == 0:
            for j in range(2):
                comment_data = CommentCreate(
                    user_id=user_ids[j % len(user_ids)],
                    text=f"Comment {j+1} on review {i+1}"
                )
                await review_repo.add_comment(review.review_id, comment_data)

        if i % 2 == 0:
            for _ in range(3):
                await review_repo.increment_reaction(review.review_id, "like")
        else:
            await review_repo.increment_reaction(review.review_id, "dislike")

    print(f"Created {len(reviews_created)} reviews in MongoDB")
    return reviews_created


async def seed_redis_menu_cache():
    print("Seeding Redis with menu cache...")
    menu_repo = MenuRepositorySQL(db)
    menu_cache = MenuCacheRedis()

    items = await menu_repo.get_active_menu_items()
    if not items:
        print("No menu items found in SQL database. Please seed SQL database first.")
        return

    items_dict = [dict(item) for item in items]
    await menu_cache.cache_active_menu(items_dict)
    print(f"Cached {len(items_dict)} active menu items")

    for item in items:
        item_dict = dict(item)
        await menu_cache.cache_menu_item(item['id'], item_dict)

    categories = set(item['category_id'] for item in items)
    for category_id in categories:
        category_items = await menu_repo.get_menu_items_by_category(category_id)
        items_dict = [dict(item) for item in category_items]
        await menu_cache.cache_category_menu(category_id, items_dict)
        print(f"Cached {len(items_dict)} items for category {category_id}")

    for i, item in enumerate(items[:10]):
        await menu_cache.increment_menu_item_popularity(item['id'], float(10 - i))
    print("Added popularity scores to top 10 items")


async def seed_redis_sessions():
    print("Seeding Redis with test sessions...")
    menu_cache = MenuCacheRedis()

    for i in range(5):
        session_id = f"test_session_{i}"
        session_data = {
            "user_id": str(uuid4()),
            "cart": [f"item{j}" for j in range(i + 1)],
            "created_at": datetime.utcnow().isoformat()
        }
        await menu_cache.set_session_data(session_id, session_data, 3600)
    print("Created 5 test sessions")


async def main():
    print("Starting NoSQL data seeding...")
    print("=" * 60)

    try:
        await db.connect()
        await mongodb.connect()
        await redis_client.connect()
        print("Connected to all databases\n")

        await seed_mongodb_reviews()
        print()

        await seed_redis_menu_cache()
        print()
        await seed_redis_sessions()
        print()

        print("=" * 60)
        print("Seeding completed successfully!")

    except Exception as e:
        print(f"Error during seeding: {e}")
        raise
    finally:
        await db.disconnect()
        await mongodb.disconnect()
        await redis_client.disconnect()
        print("Disconnected from all databases")


if __name__ == "__main__":
    asyncio.run(main())

