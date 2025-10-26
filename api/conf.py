import os

TEST_API_HOST = os.getenv("TEST_API_HOST", "0.0.0.0")
TEST_API_PORT = int(os.getenv("TEST_API_PORT", "8000"))

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://pguser:qwerty@127.0.0.1:5440/test_db")
