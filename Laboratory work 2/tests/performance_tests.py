import asyncio
import time
import statistics
from typing import List, Dict, Any
from uuid import UUID, uuid4
import pytest
from datetime import datetime

from database.postgres_connection import db
from database.mongodb_connection import mongodb
from database.redis_connection import redis_client
from repositories.review_repository_sql import ReviewRepositorySQL
from repositories.review_repository_mongodb import ReviewRepositoryMongoDB
from repositories.menu_repository_sql import MenuRepositorySQL
from repositories.menu_cache_redis import MenuCacheRedis
from models.sql_models import ReviewCreateSQL, CommentCreateSQL, ReactionCreateSQL, TagCreateSQL
from models.nosql_models import ReviewCreate, CommentCreate, ReactionUpdate


class PerformanceTestResults:
    def __init__(self):
        self.results: Dict[str, List[float]] = {}

    def add_result(self, test_name: str, duration: float):
        if test_name not in self.results:
            self.results[test_name] = []
        self.results[test_name].append(duration)

    def get_stats(self, test_name: str) -> Dict[str, float]:
        if test_name not in self.results or len(self.results[test_name]) == 0:
            return {}
        times = self.results[test_name]
        return {
            "min": min(times),
            "max": max(times),
            "mean": statistics.mean(times),
            "median": statistics.median(times),
            "stdev": statistics.stdev(times) if len(times) > 1 else 0.0,
            "count": len(times)
        }

    def print_summary(self):
        print("\n" + "="*80)
        print("PERFORMANCE TEST RESULTS SUMMARY")
        print("="*80)
        for test_name in sorted(self.results.keys()):
            stats = self.get_stats(test_name)
            if stats:
                print(f"\n{test_name}:")
                print(f"  Count: {stats['count']}")
                print(f"  Min: {stats['min']*1000:.2f}ms")
                print(f"  Max: {stats['max']*1000:.2f}ms")
                print(f"  Mean: {stats['mean']*1000:.2f}ms")
                print(f"  Median: {stats['median']*1000:.2f}ms")
                print(f"  Std Dev: {stats['stdev']*1000:.2f}ms")


results = PerformanceTestResults()


async def measure_time(func, *args, **kwargs):
    start = time.perf_counter()
    result = await func(*args, **kwargs)
    duration = time.perf_counter() - start
    return result, duration


@pytest.mark.asyncio
class TestReviewPerformance:
    @pytest.fixture(autouse=True)
    async def setup(self):
        self.review_repo_sql = ReviewRepositorySQL(db)
        self.review_repo_mongodb = ReviewRepositoryMongoDB()
        self.test_customer_id = uuid4()
        self.test_order_id = uuid4()
        self.test_user_id = uuid4()

    async def test_create_review_sql(self):
        review_data = ReviewCreateSQL(
            customer_id=self.test_customer_id,
            order_id=self.test_order_id,
            rating=5,
            comment="Great food!"
        )
        _, duration = await measure_time(
            self.review_repo_sql.create_review,
            review_data
        )
        results.add_result("create_review_sql", duration)
        assert duration < 1.0

    async def test_create_review_mongodb(self):
        review_data = ReviewCreate(
            review_id=uuid4(),
            customer_id=self.test_customer_id,
            order_id=self.test_order_id,
            rating=5,
            comment="Great food!",
            tags=["food", "service"]
        )
        _, duration = await measure_time(
            self.review_repo_mongodb.create_review,
            review_data
        )
        results.add_result("create_review_mongodb", duration)
        assert duration < 1.0

    async def test_read_review_with_comments_sql(self):
        review_data = ReviewCreateSQL(
            customer_id=self.test_customer_id,
            order_id=self.test_order_id,
            rating=5,
            comment="Test review"
        )
        review_id = await self.review_repo_sql.create_review(review_data)

        for i in range(5):
            comment_data = CommentCreateSQL(
                user_id=self.test_user_id,
                text=f"Comment {i}"
            )
            await self.review_repo_sql.add_comment(review_id, comment_data)

        for i in range(10):
            reaction_data = ReactionCreateSQL(
                user_id=uuid4(),
                reaction_type="like" if i % 2 == 0 else "dislike"
            )
            await self.review_repo_sql.add_reaction(review_id, reaction_data)

        _, duration = await measure_time(
            self.review_repo_sql.get_review_full,
            review_id
        )
        results.add_result("read_review_with_comments_sql", duration)
        assert duration < 1.0

    async def test_read_review_with_comments_mongodb(self):
        review_data = ReviewCreate(
            review_id=uuid4(),
            customer_id=self.test_customer_id,
            order_id=self.test_order_id,
            rating=5,
            comment="Test review",
            tags=["test"]
        )
        review = await self.review_repo_mongodb.create_review(review_data)

        for i in range(5):
            comment_data = CommentCreate(
                user_id=self.test_user_id,
                text=f"Comment {i}"
            )
            await self.review_repo_mongodb.add_comment(review.review_id, comment_data)

        for i in range(10):
            await self.review_repo_mongodb.increment_reaction(
                review.review_id,
                "like" if i % 2 == 0 else "dislike"
            )

        _, duration = await measure_time(
            self.review_repo_mongodb.get_review_by_id,
            review.review_id
        )
        results.add_result("read_review_with_comments_mongodb", duration)
        assert duration < 1.0

    async def test_search_reviews_by_tags_sql(self):
        for i in range(10):
            review_data = ReviewCreateSQL(
                customer_id=self.test_customer_id,
                order_id=self.test_order_id,
                rating=4,
                comment=f"Review {i}"
            )
            review_id = await self.review_repo_sql.create_review(review_data)
            tag_data = TagCreateSQL(tag=f"tag{i % 3}")
            await self.review_repo_sql.add_tag(review_id, tag_data)

        _, duration = await measure_time(
            self.review_repo_sql.get_reviews_by_tags,
            ["tag0", "tag1"]
        )
        results.add_result("search_reviews_by_tags_sql", duration)
        assert duration < 1.0

    async def test_search_reviews_by_tags_mongodb(self):
        for i in range(10):
            review_data = ReviewCreate(
                review_id=uuid4(),
                customer_id=self.test_customer_id,
                order_id=self.test_order_id,
                rating=4,
                comment=f"Review {i}",
                tags=[f"tag{i % 3}"]
            )
            await self.review_repo_mongodb.create_review(review_data)

        _, duration = await measure_time(
            self.review_repo_mongodb.get_reviews_by_tags,
            ["tag0", "tag1"]
        )
        results.add_result("search_reviews_by_tags_mongodb", duration)
        assert duration < 1.0

    async def test_add_nested_comment_sql(self):
        review_data = ReviewCreateSQL(
            customer_id=self.test_customer_id,
            order_id=self.test_order_id,
            rating=5,
            comment="Test"
        )
        review_id = await self.review_repo_sql.create_review(review_data)

        comment_data = CommentCreateSQL(
            user_id=self.test_user_id,
            text="Nested comment"
        )
        _, duration = await measure_time(
            self.review_repo_sql.add_comment,
            review_id,
            comment_data
        )
        results.add_result("add_nested_comment_sql", duration)
        assert duration < 1.0

    async def test_add_nested_comment_mongodb(self):
        review_data = ReviewCreate(
            review_id=uuid4(),
            customer_id=self.test_customer_id,
            order_id=self.test_order_id,
            rating=5,
            comment="Test"
        )
        review = await self.review_repo_mongodb.create_review(review_data)

        comment_data = CommentCreate(
            user_id=self.test_user_id,
            text="Nested comment"
        )
        _, duration = await measure_time(
            self.review_repo_mongodb.add_comment,
            review.review_id,
            comment_data
        )
        results.add_result("add_nested_comment_mongodb", duration)
        assert duration < 1.0

    async def test_update_reactions_sql(self):
        review_data = ReviewCreateSQL(
            customer_id=self.test_customer_id,
            order_id=self.test_order_id,
            rating=5,
            comment="Test"
        )
        review_id = await self.review_repo_sql.create_review(review_data)

        reaction_data = ReactionCreateSQL(
            user_id=self.test_user_id,
            reaction_type="like"
        )
        _, duration = await measure_time(
            self.review_repo_sql.add_reaction,
            review_id,
            reaction_data
        )
        results.add_result("update_reactions_sql", duration)
        assert duration < 1.0

    async def test_update_reactions_mongodb(self):
        review_data = ReviewCreate(
            review_id=uuid4(),
            customer_id=self.test_customer_id,
            order_id=self.test_order_id,
            rating=5,
            comment="Test"
        )
        review = await self.review_repo_mongodb.create_review(review_data)

        _, duration = await measure_time(
            self.review_repo_mongodb.increment_reaction,
            review.review_id,
            "like"
        )
        results.add_result("update_reactions_mongodb", duration)
        assert duration < 1.0


@pytest.mark.asyncio
class TestMenuPerformance:
    @pytest.fixture(autouse=True)
    async def setup(self):
        self.menu_repo_sql = MenuRepositorySQL(db)
        self.menu_cache_redis = MenuCacheRedis()

    async def test_get_active_menu_sql(self):
        _, duration = await measure_time(
            self.menu_repo_sql.get_active_menu_items
        )
        results.add_result("get_active_menu_sql", duration)
        assert duration < 1.0

    async def test_get_active_menu_redis_cached(self):
        items = await self.menu_repo_sql.get_active_menu_items()
        items_dict = [dict(item) for item in items]
        await self.menu_cache_redis.cache_active_menu(items_dict)

        _, duration = await measure_time(
            self.menu_cache_redis.get_active_menu
        )
        results.add_result("get_active_menu_redis_cached", duration)
        assert duration < 0.1

    async def test_get_active_menu_redis_uncached(self):
        await self.menu_cache_redis.invalidate_all_menu_cache()

        async def get_and_cache():
            items = await self.menu_repo_sql.get_active_menu_items()
            items_dict = [dict(item) for item in items]
            await self.menu_cache_redis.cache_active_menu(items_dict)
            return items_dict

        _, duration = await measure_time(get_and_cache)
        results.add_result("get_active_menu_redis_uncached", duration)
        assert duration < 1.0

    async def test_get_menu_item_by_id_sql(self):
        items = await self.menu_repo_sql.get_active_menu_items()
        if items:
            item_id = items[0]['id']
            _, duration = await measure_time(
                self.menu_repo_sql.get_menu_item_by_id,
                item_id
            )
            results.add_result("get_menu_item_by_id_sql", duration)
            assert duration < 1.0

    async def test_get_menu_item_by_id_redis_cached(self):
        items = await self.menu_repo_sql.get_active_menu_items()
        if items:
            item = items[0]
            item_id = item['id']
            await self.menu_cache_redis.cache_menu_item(item_id, dict(item))

            _, duration = await measure_time(
                self.menu_cache_redis.get_menu_item,
                item_id
            )
            results.add_result("get_menu_item_by_id_redis_cached", duration)
            assert duration < 0.1

    async def test_get_menu_by_category_sql(self):
        items = await self.menu_repo_sql.get_active_menu_items()
        if items:
            category_id = items[0]['category_id']
            _, duration = await measure_time(
                self.menu_repo_sql.get_menu_items_by_category,
                category_id
            )
            results.add_result("get_menu_by_category_sql", duration)
            assert duration < 1.0

    async def test_get_menu_by_category_redis_cached(self):
        items = await self.menu_repo_sql.get_active_menu_items()
        if items:
            category_id = items[0]['category_id']
            category_items = await self.menu_repo_sql.get_menu_items_by_category(category_id)
            items_dict = [dict(item) for item in category_items]
            await self.menu_cache_redis.cache_category_menu(category_id, items_dict)

            _, duration = await measure_time(
                self.menu_cache_redis.get_category_menu,
                category_id
            )
            results.add_result("get_menu_by_category_redis_cached", duration)
            assert duration < 0.1

    async def test_increment_popularity_redis(self):
        items = await self.menu_repo_sql.get_active_menu_items()
        if items:
            item_id = items[0]['id']
            _, duration = await measure_time(
                self.menu_cache_redis.increment_menu_item_popularity,
                item_id,
                1.0
            )
            results.add_result("increment_popularity_redis", duration)
            assert duration < 0.1

    async def test_get_popular_items_redis(self):
        _, duration = await measure_time(
            self.menu_cache_redis.get_popular_menu_items,
            10
        )
        results.add_result("get_popular_items_redis", duration)
        assert duration < 0.1


@pytest.mark.asyncio
class TestRedisSpecificQueries:
    @pytest.fixture(autouse=True)
    async def setup(self):
        self.menu_cache_redis = MenuCacheRedis()

    async def test_session_operations(self):
        session_id = "test_session_123"
        session_data = {"user_id": str(uuid4()), "cart": ["item1", "item2"]}

        _, duration_set = await measure_time(
            self.menu_cache_redis.set_session_data,
            session_id,
            session_data,
            3600
        )
        results.add_result("set_session_redis", duration_set)

        _, duration_get = await measure_time(
            self.menu_cache_redis.get_session_data,
            session_id
        )
        results.add_result("get_session_redis", duration_get)

        assert duration_set < 0.1
        assert duration_get < 0.1

    async def test_rate_limiting(self):
        rate_key = "test_rate_limit"
        limit = 100
        window = 60

        _, duration = await measure_time(
            self.menu_cache_redis.check_rate_limit,
            rate_key,
            limit,
            window
        )
        results.add_result("check_rate_limit_redis", duration)
        assert duration < 0.1


def pytest_sessionfinish(session, exitstatus):
    results.print_summary()

