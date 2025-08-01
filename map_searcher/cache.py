from django_redis import get_redis_connection

redis = get_redis_connection("default")

def set_cache(key: str, value: str, expire_seconds: int = 300):
    redis.set(key, value, ex=expire_seconds)

def get_cache(key: str):
    value = redis.get(key)
    if value is None:
        from .redis_keys import create_range_keys
        create_range_keys()
        return "empty"
    return value.decode('utf-8')  # т.к. redis возвращает bytes

def delete_cache(key: str):
    redis.delete(key)

def update_cache_keep_ttl(key: str, new_value: str):
    redis.set(key, new_value, keepttl=True)