from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    host: str = "localhost"
    port: int = 5433
    name: str = "restaurant_db"
    user: str = "postgres"
    password: str = "postgres"

    model_config = {
        "env_file": ".env",
        "env_prefix": "DB_"
    }


class MongoDBSettings(BaseSettings):
    host: str = "localhost"
    port: int = 27017
    database: str = "restaurant_db"
    username: str = "admin"
    password: str = "admin123"

    model_config = {
        "env_file": ".env",
        "env_prefix": "MONGODB_"
    }

    @property
    def connection_string(self) -> str:
        if self.username and self.password:
            return f"mongodb://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}?authSource=admin"
        return f"mongodb://{self.host}:{self.port}/{self.database}"


class RedisSettings(BaseSettings):
    host: str = "localhost"
    port: int = 6379
    password: str = ""
    db: int = 0

    model_config = {
        "env_file": ".env",
        "env_prefix": "REDIS_"
    }

    @property
    def connection_url(self) -> str:
        if self.password:
            return f"redis://:{self.password}@{self.host}:{self.port}/{self.db}"
        return f"redis://{self.host}:{self.port}/{self.db}"


db_settings = DatabaseSettings()
mongodb_settings = MongoDBSettings()
redis_settings = RedisSettings()

