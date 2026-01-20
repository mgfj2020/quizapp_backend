
import os
import redis
import json
from dotenv import load_dotenv

# Load .env
load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_USERNAME = os.getenv("REDIS_USERNAME", "default")
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD")
REDIS_DB = int(os.getenv("REDIS_DB", 0))

print(f"Connecting to {REDIS_HOST}:{REDIS_PORT}...")

try:
    r = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        username=REDIS_USERNAME,
        password=REDIS_PASSWORD,
        db=REDIS_DB,
        decode_responses=True
    )
    
    # Test ping
    pong = r.ping()
    print(f"Ping: {pong}")
    
    # Test write
    test_data = {"test": "data", "message": "Manual test write"}
    r.lpush("document_queue", json.dumps(test_data))
    print("Write to 'document_queue' successful.")
    
    # Check length
    length = r.llen("document_queue")
    print(f"Queue length: {length}")
    
except Exception as e:
    print(f"Error: {e}")
