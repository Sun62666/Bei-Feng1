from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

# 加载 .env（指定路径）
env_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(env_path)

uri = os.getenv("NEO4J_URI")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")

print(f"URI: {uri}")
print(f"Username: {username}")
print(f"Password: {password}")  # 直接打印密码，确认是否正确加载（测试后删除此行）

try:
    driver = GraphDatabase.driver(uri, auth=(username, password))
    with driver.session() as session:
        result = session.run("RETURN 'Hello, Neo4j!' AS message")
        record = result.single()
        if record:
            print("连接成功！", record["message"])
    driver.close()
except Exception as e:
    print("连接失败：", str(e))