from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import HTMLResponse
from typing import List, Optional
from uuid import UUID

from database.postgres_connection import db
from database.mongodb_connection import mongodb
from database.redis_connection import redis_client
from repositories.review_repository_sql import ReviewRepositorySQL
from repositories.review_repository_mongodb import ReviewRepositoryMongoDB
from repositories.menu_repository_sql import MenuRepositorySQL
from repositories.menu_cache_redis import MenuCacheRedis
from models.sql_models import ReviewCreateSQL, CommentCreateSQL, ReactionCreateSQL, TagCreateSQL
from models.nosql_models import ReviewCreate, CommentCreate, ReactionUpdate


router = APIRouter()


def get_review_repo_sql() -> ReviewRepositorySQL:
    return ReviewRepositorySQL(db)


def get_review_repo_mongodb() -> ReviewRepositoryMongoDB:
    return ReviewRepositoryMongoDB()


def get_menu_repo_sql() -> MenuRepositorySQL:
    return MenuRepositorySQL(db)


def get_menu_cache_redis() -> MenuCacheRedis:
    return MenuCacheRedis()


@router.post("/reviews/sql", summary="Create review (SQL)")
async def create_review_sql(
    review_data: ReviewCreateSQL,
    review_repo: ReviewRepositorySQL = Depends(get_review_repo_sql)
):
    try:
        review_id = await review_repo.create_review(review_data)
        return {"review_id": str(review_id), "message": "Review created successfully (SQL)"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/reviews/sql/{review_id}", summary="Get review by ID (SQL)")
async def get_review_sql(
    review_id: UUID,
    review_repo: ReviewRepositorySQL = Depends(get_review_repo_sql)
):
    review = await review_repo.get_review_full(review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review.model_dump()


@router.post("/reviews/sql/{review_id}/comments", summary="Add comment to review (SQL)")
async def add_comment_sql(
    review_id: UUID,
    comment_data: CommentCreateSQL,
    review_repo: ReviewRepositorySQL = Depends(get_review_repo_sql)
):
    try:
        comment_id = await review_repo.add_comment(review_id, comment_data)
        return {"comment_id": str(comment_id), "message": "Comment added successfully (SQL)"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/reviews/sql/{review_id}/reactions", summary="Add reaction to review (SQL)")
async def add_reaction_sql(
    review_id: UUID,
    reaction_data: ReactionCreateSQL,
    review_repo: ReviewRepositorySQL = Depends(get_review_repo_sql)
):
    try:
        reaction_id = await review_repo.add_reaction(review_id, reaction_data)
        return {"reaction_id": str(reaction_id), "message": "Reaction added successfully (SQL)"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/reviews/sql/{review_id}/tags", summary="Add tag to review (SQL)")
async def add_tag_sql(
    review_id: UUID,
    tag_data: TagCreateSQL,
    review_repo: ReviewRepositorySQL = Depends(get_review_repo_sql)
):
    try:
        tag_id = await review_repo.add_tag(review_id, tag_data)
        return {"tag_id": str(tag_id), "message": "Tag added successfully (SQL)"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/reviews/sql", summary="Get all reviews (SQL)")
async def get_all_reviews_sql(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    review_repo: ReviewRepositorySQL = Depends(get_review_repo_sql)
):
    reviews = await review_repo.get_all_reviews(limit, offset)
    return [dict(review) for review in reviews]


@router.post("/reviews/mongodb", summary="Create review (MongoDB)")
async def create_review_mongodb(
    review_data: ReviewCreate,
    review_repo: ReviewRepositoryMongoDB = Depends(get_review_repo_mongodb)
):
    try:
        review = await review_repo.create_review(review_data)
        return {"review": review.model_dump(), "message": "Review created successfully (MongoDB)"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/reviews/mongodb/{review_id}", summary="Get review by ID (MongoDB)")
async def get_review_mongodb(
    review_id: UUID,
    review_repo: ReviewRepositoryMongoDB = Depends(get_review_repo_mongodb)
):
    review = await review_repo.get_review_by_id(review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review.model_dump()


@router.post("/reviews/mongodb/{review_id}/comments", summary="Add comment to review (MongoDB)")
async def add_comment_mongodb(
    review_id: UUID,
    comment_data: CommentCreate,
    review_repo: ReviewRepositoryMongoDB = Depends(get_review_repo_mongodb)
):
    try:
        review = await review_repo.add_comment(review_id, comment_data)
        if not review:
            raise HTTPException(status_code=404, detail="Review not found")
        return {"review": review.model_dump(), "message": "Comment added successfully (MongoDB)"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/reviews/mongodb/{review_id}/reactions", summary="Update reactions (MongoDB)")
async def update_reactions_mongodb(
    review_id: UUID,
    reactions: ReactionUpdate,
    review_repo: ReviewRepositoryMongoDB = Depends(get_review_repo_mongodb)
):
    try:
        review = await review_repo.update_reactions(review_id, reactions)
        if not review:
            raise HTTPException(status_code=404, detail="Review not found")
        return {"review": review.model_dump(), "message": "Reactions updated successfully (MongoDB)"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/reviews/mongodb/{review_id}/reactions/increment", summary="Increment reaction (MongoDB)")
async def increment_reaction_mongodb(
    review_id: UUID,
    reaction_type: str = Query(..., regex="^(like|dislike)$"),
    review_repo: ReviewRepositoryMongoDB = Depends(get_review_repo_mongodb)
):
    try:
        review = await review_repo.increment_reaction(review_id, reaction_type)
        if not review:
            raise HTTPException(status_code=404, detail="Review not found")
        return {"review": review.model_dump(), "message": f"{reaction_type} incremented successfully (MongoDB)"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/reviews/mongodb", summary="Get all reviews (MongoDB)")
async def get_all_reviews_mongodb(
    limit: int = Query(100, ge=1, le=1000),
    skip: int = Query(0, ge=0),
    review_repo: ReviewRepositoryMongoDB = Depends(get_review_repo_mongodb)
):
    reviews = await review_repo.get_all_reviews(limit, skip)
    return [review.model_dump() for review in reviews]


@router.get("/reviews/mongodb/by-tags", summary="Get reviews by tags (MongoDB)")
async def get_reviews_by_tags_mongodb(
    tags: List[str] = Query(...),
    review_repo: ReviewRepositoryMongoDB = Depends(get_review_repo_mongodb)
):
    reviews = await review_repo.get_reviews_by_tags(tags)
    return [review.model_dump() for review in reviews]


@router.get("/menu/sql", summary="Get active menu items (SQL)")
async def get_menu_sql(
    menu_repo: MenuRepositorySQL = Depends(get_menu_repo_sql)
):
    items = await menu_repo.get_active_menu_items()
    return [dict(item) for item in items]


@router.get("/menu/sql/{item_id}", summary="Get menu item by ID (SQL)")
async def get_menu_item_sql(
    item_id: UUID,
    menu_repo: MenuRepositorySQL = Depends(get_menu_repo_sql)
):
    item = await menu_repo.get_menu_item_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return dict(item)


@router.get("/menu/sql/category/{category_id}", summary="Get menu items by category (SQL)")
async def get_menu_by_category_sql(
    category_id: UUID,
    menu_repo: MenuRepositorySQL = Depends(get_menu_repo_sql)
):
    items = await menu_repo.get_menu_items_by_category(category_id)
    return [dict(item) for item in items]


@router.get("/menu/redis", summary="Get active menu items (Redis cache)")
async def get_menu_redis(
    menu_repo: MenuRepositorySQL = Depends(get_menu_repo_sql),
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    cached_menu = await menu_cache.get_active_menu()
    if cached_menu:
        return {"source": "cache", "items": cached_menu}

    items = await menu_repo.get_active_menu_items()
    items_dict = [dict(item) for item in items]
    await menu_cache.cache_active_menu(items_dict)
    return {"source": "database", "items": items_dict}


@router.get("/menu/redis/{item_id}", summary="Get menu item by ID (Redis cache)")
async def get_menu_item_redis(
    item_id: UUID,
    menu_repo: MenuRepositorySQL = Depends(get_menu_repo_sql),
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    cached_item = await menu_cache.get_menu_item(item_id)
    if cached_item:
        return {"source": "cache", "item": cached_item}

    item = await menu_repo.get_menu_item_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    item_dict = dict(item)
    await menu_cache.cache_menu_item(item_id, item_dict)
    return {"source": "database", "item": item_dict}


@router.get("/menu/redis/category/{category_id}", summary="Get menu items by category (Redis cache)")
async def get_menu_by_category_redis(
    category_id: UUID,
    menu_repo: MenuRepositorySQL = Depends(get_menu_repo_sql),
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    cached_items = await menu_cache.get_category_menu(category_id)
    if cached_items:
        return {"source": "cache", "items": cached_items}

    items = await menu_repo.get_menu_items_by_category(category_id)
    items_dict = [dict(item) for item in items]
    await menu_cache.cache_category_menu(category_id, items_dict)
    return {"source": "database", "items": items_dict}


@router.post("/menu/redis/{item_id}/popularity", summary="Increment menu item popularity")
async def increment_popularity(
    item_id: UUID,
    increment: float = Query(1.0, ge=0.0),
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    success = await menu_cache.increment_menu_item_popularity(item_id, increment)
    if success:
        return {"message": "Popularity incremented successfully"}
    raise HTTPException(status_code=500, detail="Failed to increment popularity")


@router.get("/menu/redis/popular", summary="Get popular menu items")
async def get_popular_menu(
    limit: int = Query(10, ge=1, le=100),
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    popular_items = await menu_cache.get_popular_menu_items(limit)
    return {"items": [{"item_id": str(item_id), "score": score} for item_id, score in popular_items]}


@router.delete("/menu/redis/cache", summary="Invalidate all menu cache")
async def invalidate_menu_cache(
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    success = await menu_cache.invalidate_all_menu_cache()
    if success:
        return {"message": "Menu cache invalidated successfully"}
    raise HTTPException(status_code=500, detail="Failed to invalidate cache")


@router.post("/redis/session/{session_id}", summary="Set session data")
async def set_session(
    session_id: str,
    data: dict,
    ttl: int = Query(3600, ge=1),
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    success = await menu_cache.set_session_data(session_id, data, ttl)
    if success:
        return {"message": "Session data set successfully"}
    raise HTTPException(status_code=500, detail="Failed to set session data")


@router.get("/redis/session/{session_id}", summary="Get session data")
async def get_session(
    session_id: str,
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    data = await menu_cache.get_session_data(session_id)
    if data:
        return {"session_id": session_id, "data": data}
    raise HTTPException(status_code=404, detail="Session not found")


@router.get("/redis/rate-limit/{key}", summary="Check rate limit")
async def check_rate_limit(
    key: str,
    limit: int = Query(100, ge=1),
    window: int = Query(60, ge=1),
    menu_cache: MenuCacheRedis = Depends(get_menu_cache_redis)
):
    allowed, remaining = await menu_cache.check_rate_limit(key, limit, window)
    return {
        "allowed": allowed,
        "remaining": remaining,
        "limit": limit,
        "window": window
    }


@router.get("/performance/comparison", summary="Get performance comparison results")
async def get_performance_comparison():
    return {
        "message": "Run 'pytest tests/performance_tests.py -v -s' to get performance comparison results",
        "test_categories": {
            "reviews": [
                "create_review_sql vs create_review_mongodb",
                "read_review_with_comments_sql vs read_review_with_comments_mongodb",
                "search_reviews_by_tags_sql vs search_reviews_by_tags_mongodb",
                "add_nested_comment_sql vs add_nested_comment_mongodb",
                "update_reactions_sql vs update_reactions_mongodb"
            ],
            "menu": [
                "get_active_menu_sql vs get_active_menu_redis_cached",
                "get_menu_item_by_id_sql vs get_menu_item_by_id_redis_cached",
                "get_menu_by_category_sql vs get_menu_by_category_redis_cached"
            ],
            "redis_specific": [
                "increment_popularity_redis",
                "get_popular_items_redis",
                "set_session_redis",
                "get_session_redis",
                "check_rate_limit_redis"
            ]
        },
        "expected_results": {
            "mongodb": "Faster for reading reviews with nested data (single query vs JOIN)",
            "redis_cached": "Much faster for cached menu items (microseconds vs milliseconds)",
            "sql": "Better for transactional operations and complex queries with aggregations"
        }
    }


@router.get("/", response_class=HTMLResponse, summary="Web interface")
async def web_interface():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Система управління рестораном - NoSQL</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1400px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            h1 {
                color: #333;
                text-align: center;
            }
            .section {
                background: white;
                padding: 20px;
                margin: 20px 0;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .section h2 {
                color: #555;
                border-bottom: 2px solid #4CAF50;
                padding-bottom: 10px;
            }
            button {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                margin: 5px;
            }
            button:hover {
                background-color: #45a049;
            }
            button.mongodb {
                background-color: #13aa52;
            }
            button.redis {
                background-color: #dc382d;
            }
            .result {
                margin-top: 10px;
                padding: 10px;
                background-color: #f9f9f9;
                border-radius: 4px;
                border-left: 4px solid #4CAF50;
                max-height: 400px;
                overflow-y: auto;
            }
            pre {
                background-color: #f4f4f4;
                padding: 10px;
                border-radius: 4px;
                overflow-x: auto;
                margin: 0;
            }
            input, select {
                padding: 8px;
                margin: 5px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            .db-label {
                display: inline-block;
                padding: 2px 8px;
                border-radius: 3px;
                font-size: 12px;
                margin-left: 5px;
            }
            .sql-label { background-color: #336791; color: white; }
            .mongodb-label { background-color: #13aa52; color: white; }
            .redis-label { background-color: #dc382d; color: white; }
        </style>
    </head>
    <body>
        <h1>🍽️ Система управління рестораном - NoSQL</h1>
        
        <div class="section">
            <h2>Reviews - SQL <span class="db-label sql-label">PostgreSQL</span></h2>
            <button onclick="getAllReviewsSQL()">Отримати всі reviews (SQL)</button>
            <div>
                <input type="text" id="reviewIdSQL" placeholder="Review ID (UUID)">
                <button onclick="getReviewSQL()">Отримати review (SQL)</button>
            </div>
            <div id="reviewsSQLResult" class="result"></div>
        </div>

        <div class="section">
            <h2>Reviews - MongoDB <span class="db-label mongodb-label">MongoDB</span></h2>
            <button onclick="getAllReviewsMongoDB()">Отримати всі reviews (MongoDB)</button>
            <div>
                <input type="text" id="reviewIdMongoDB" placeholder="Review ID (UUID)">
                <button onclick="getReviewMongoDB()">Отримати review (MongoDB)</button>
            </div>
            <div>
                <input type="text" id="tagsSearch" placeholder="Теги (через кому)">
                <button onclick="searchReviewsByTags()">Пошук по тегах</button>
            </div>
            <div id="reviewsMongoDBResult" class="result"></div>
        </div>

        <div class="section">
            <h2>Menu - SQL <span class="db-label sql-label">PostgreSQL</span></h2>
            <button onclick="getMenuSQL()">Отримати меню (SQL)</button>
            <div>
                <input type="text" id="menuItemIdSQL" placeholder="Menu Item ID (UUID)">
                <button onclick="getMenuItemSQL()">Отримати страву (SQL)</button>
            </div>
            <div id="menuSQLResult" class="result"></div>
        </div>

        <div class="section">
            <h2>Menu - Redis Cache <span class="db-label redis-label">Redis</span></h2>
            <button onclick="getMenuRedis()">Отримати меню (Redis Cache)</button>
            <div>
                <input type="text" id="menuItemIdRedis" placeholder="Menu Item ID (UUID)">
                <button onclick="getMenuItemRedis()">Отримати страву (Redis Cache)</button>
            </div>
            <button onclick="getPopularItems()">Топ популярних страв</button>
            <div id="menuRedisResult" class="result"></div>
        </div>

        <div class="section">
            <h2>Redis - Додаткові функції <span class="db-label redis-label">Redis</span></h2>
            <div>
                <input type="text" id="sessionKey" placeholder="Session Key">
                <input type="text" id="sessionValue" placeholder="Session Value">
                <button onclick="setSession()">Зберегти сесію</button>
                <button onclick="getSession()">Отримати сесію</button>
            </div>
            <div>
                <input type="text" id="rateLimitKey" placeholder="Rate Limit Key">
                <button onclick="checkRateLimit()">Перевірити Rate Limit</button>
            </div>
            <div id="redisResult" class="result"></div>
        </div>

        <script>
            const API_BASE = window.location.origin;
            
            async function getAllReviewsSQL() {
                try {
                    const response = await fetch(`${API_BASE}/reviews/sql`);
                    const data = await response.json();
                    document.getElementById('reviewsSQLResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('reviewsSQLResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getReviewSQL() {
                const reviewId = document.getElementById('reviewIdSQL').value;
                if (!reviewId) {
                    alert('Будь ласка, введіть Review ID');
                    return;
                }
                try {
                    const response = await fetch(`${API_BASE}/reviews/sql/${reviewId}`);
                    const data = await response.json();
                    document.getElementById('reviewsSQLResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('reviewsSQLResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getAllReviewsMongoDB() {
                try {
                    const response = await fetch(`${API_BASE}/reviews/mongodb`);
                    const data = await response.json();
                    document.getElementById('reviewsMongoDBResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('reviewsMongoDBResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getReviewMongoDB() {
                const reviewId = document.getElementById('reviewIdMongoDB').value;
                if (!reviewId) {
                    alert('Будь ласка, введіть Review ID');
                    return;
                }
                try {
                    const response = await fetch(`${API_BASE}/reviews/mongodb/${reviewId}`);
                    const data = await response.json();
                    document.getElementById('reviewsMongoDBResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('reviewsMongoDBResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function searchReviewsByTags() {
                const tags = document.getElementById('tagsSearch').value;
                if (!tags) {
                    alert('Будь ласка, введіть теги');
                    return;
                }
                try {
                    const tagList = tags.split(',').map(t => t.trim());
                    const response = await fetch(`${API_BASE}/reviews/mongodb/search/tags?tags=${tagList.join('&tags=')}`);
                    const data = await response.json();
                    document.getElementById('reviewsMongoDBResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('reviewsMongoDBResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getMenuSQL() {
                try {
                    const response = await fetch(`${API_BASE}/menu/sql`);
                    const data = await response.json();
                    document.getElementById('menuSQLResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('menuSQLResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getMenuItemSQL() {
                const itemId = document.getElementById('menuItemIdSQL').value;
                if (!itemId) {
                    alert('Будь ласка, введіть Menu Item ID');
                    return;
                }
                try {
                    const response = await fetch(`${API_BASE}/menu/sql/${itemId}`);
                    const data = await response.json();
                    document.getElementById('menuSQLResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('menuSQLResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getMenuRedis() {
                try {
                    const response = await fetch(`${API_BASE}/menu/redis`);
                    const data = await response.json();
                    document.getElementById('menuRedisResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('menuRedisResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getMenuItemRedis() {
                const itemId = document.getElementById('menuItemIdRedis').value;
                if (!itemId) {
                    alert('Будь ласка, введіть Menu Item ID');
                    return;
                }
                try {
                    const response = await fetch(`${API_BASE}/menu/redis/${itemId}`);
                    const data = await response.json();
                    document.getElementById('menuRedisResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('menuRedisResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getPopularItems() {
                try {
                    const response = await fetch(`${API_BASE}/menu/redis/popular`);
                    const data = await response.json();
                    document.getElementById('menuRedisResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('menuRedisResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function setSession() {
                const key = document.getElementById('sessionKey').value;
                const value = document.getElementById('sessionValue').value;
                if (!key || !value) {
                    alert('Будь ласка, введіть ключ та значення');
                    return;
                }
                try {
                    const response = await fetch(`${API_BASE}/redis/session`, {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({key, value})
                    });
                    const data = await response.json();
                    document.getElementById('redisResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('redisResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function getSession() {
                const key = document.getElementById('sessionKey').value;
                if (!key) {
                    alert('Будь ласка, введіть ключ');
                    return;
                }
                try {
                    const response = await fetch(`${API_BASE}/redis/session/${key}`);
                    const data = await response.json();
                    document.getElementById('redisResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('redisResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }

            async function checkRateLimit() {
                const key = document.getElementById('rateLimitKey').value;
                if (!key) {
                    alert('Будь ласка, введіть ключ');
                    return;
                }
                try {
                    const response = await fetch(`${API_BASE}/redis/rate-limit/${key}`);
                    const data = await response.json();
                    document.getElementById('redisResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('redisResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }
        </script>
    </body>
    </html>
    """
    return html_content

