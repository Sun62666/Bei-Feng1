# from neo4j import GraphDatabase
# from dotenv import load_dotenv
# import os
#
# # 加载.env文件的配置
# # load_dotenv()
# # 关键：与测试脚本一致，明确加载 api 目录下的 .env
# env_path = os.path.join(os.path.dirname(__file__), "../api/.env")
# load_dotenv(env_path)  # 替换原来的 load_dotenv()
#
# # 连接Neo4j（从.env读取信息）
# # NEO4J_URI = os.getenv("NEO4J_URI")
# # NEO4J_USER = os.getenv("NEO4J_USER")
# # NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
#
#
# class KGService:
#     def __init__(self):
#         # 从环境变量读取配置（与测试脚本完全一致）
#         self.uri = os.getenv("NEO4J_URI")
#         self.username = os.getenv("NEO4J_USERNAME")
#         self.password = os.getenv("NEO4J_PASSWORD")
#
#         # 打印配置（测试用，确认后可删除）
#         # print(f"KGService 配置 - URI: {self.uri}, Username: {self.username}, Password: {self.password[:5]}...")
#
#         # 初始化驱动（必须用上面读取的配置）
#         self.driver = GraphDatabase.driver(
#             self.uri,
#             auth=(self.username, self.password)  # 关键：使用环境变量中的密码
#         )
#
#     # 关闭连接
#     def close(self):
#         # 关闭驱动（释放连接）
#         if self.driver:
#             self.driver.close()
#
#     # 导入二手物品数据到知识图谱（初始化用）
#     def import_products(self):
#         with self.driver.session() as session:
#             # 示例数据（10条，够演示，可自己加）
#             products = [
#                 {"name": "iPhone13", "category": "电子产品", "price": 3500, "condition": "9成新"},
#                 {"name": "iPad Pro", "category": "电子产品", "price": 4200, "condition": "8成新"},
#                 {"name": "《Python编程》", "category": "书籍", "price": 25, "condition": "9成新"},
#                 {"name": "机械键盘", "category": "电子产品", "price": 150, "condition": "8成新"},
#                 {"name": "宿舍书桌", "category": "生活用品", "price": 120, "condition": "7成新"},
#                 {"name": "《算法图解》", "category": "书籍", "price": 30, "condition": "9成新"},
#                 {"name": "蓝牙耳机", "category": "电子产品", "price": 200, "condition": "8成新"},
#                 {"name": "行李箱", "category": "生活用品", "price": 180, "condition": "8成新"},
#                 {"name": "《深度学习》", "category": "书籍", "price": 50, "condition": "7成新"},
#                 {"name": "台灯", "category": "生活用品", "price": 60, "condition": "9成新"},
#             ]
#             # 批量导入数据
#             for p in products:
#                 session.run("""
#                     MERGE (product:Product {name: $name})
#                     SET product.category = $category, product.price = $price, product.condition = $condition
#                     MERGE (category:Category {name: $category})
#                     MERGE (product)-[:BELONGS_TO]->(category)
#                 """, name=p["name"], category=p["category"], price=p["price"], condition=p["condition"])
#             return "数据导入成功"
#
#     # 根据分类查询价格区间（给大模型用）
#     def get_price_range(self, category):
#         with self.driver.session() as session:
#             result = session.run("""
#                    MATCH (p:Product {category: $category})
#                    RETURN min(p.price) as min_price,
#                           max(p.price) as max_price,
#                           count(p) as product_count  // 统计该分类下的商品数量
#                """, category=category)
#             record = result.single()
#             if not record:
#                 return {
#                     "min_price": 0,
#                     "max_price": 0,
#                     "note": "该分类暂无历史数据"
#                 }
#             min_price = record["min_price"]
#             max_price = record["max_price"]
#             product_count = record["product_count"]
#
#             # 生成区间说明（根据商品数量和价格跨度判断）
#             if product_count < 3:
#                 note = "该分类商品较少，价格参考仅供参考"
#             elif max_price - min_price > 2000:  # 若价格跨度超过2000元，说明品类混杂
#                 note = f"该分类包含多种商品（共{product_count}件），实际同类型商品价格会更集中"
#             else:
#                 note = f"该分类商品价格较为集中（共{product_count}件）"
#
#             return {
#                 "min_price": min_price,
#                 "max_price": max_price,
#                 "note": note
#             }
#
#     # 匹配同类物品（按价格相似度排序）
#     def match_products(self, category, price):
#         with self.driver.session() as session:
#             result = session.run("""
#                 MATCH (p:Product {category: $category})
#                 RETURN p.name as name, p.price as price, p.condition as condition,
#                 abs(p.price - $user_price) as price_diff
#                 ORDER BY price_diff LIMIT 3
#             """, category=category, user_price=price)
#             matches = [{"name": r["name"], "price": r["price"], "condition": r["condition"]} for r in result]
#             return matches
#
#     def create_product(self, name, category, condition, price):
#         """创建新的Product节点并关联Category"""
#         with self.driver.session() as session:
#             session.run("""
#                 MERGE (product:Product {name: $name})
#                 SET product.category = $category,
#                     product.price = $price,
#                     product.condition = $condition
#                 MERGE (category:Category {name: $category})
#                 MERGE (product)-[:BELONGS_TO]->(category)
#             """, name=name, category=category, price=price, condition=condition)
#         return "商品创建成功"
#         # 清空数据库（删除所有节点和关系）
#
#     def clear_database(self):
#         with self.driver.session() as session:
#             session.run("MATCH (n) DETACH DELETE n")  # 核心Cypher语句
#         return "数据库已清空所有数据"
# # 初始化知识图谱服务
# kg_service = KGService()

# 新代码
from neo4j import GraphDatabase
import os


class KGService:
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI")
        self.username = os.getenv("NEO4J_USERNAME")
        self.password = os.getenv("NEO4J_PASSWORD")

        if not all([self.uri, self.username, self.password]):
            raise ValueError("Neo4j 环境变量未正确配置")

        self.driver = GraphDatabase.driver(
            self.uri,
            auth=(self.username, self.password)
        )

    def close(self):
        if self.driver:
            self.driver.close()

    def import_products(self):
        with self.driver.session() as session:
            products = [
                {"name": "iPhone13", "category": "电子产品", "price": 3500, "condition": "9成新"},
                {"name": "iPad Pro", "category": "电子产品", "price": 4200, "condition": "8成新"},
                {"name": "《Python编程》", "category": "书籍", "price": 25, "condition": "9成新"},
                {"name": "机械键盘", "category": "电子产品", "price": 150, "condition": "8成新"},
                {"name": "宿舍书桌", "category": "生活用品", "price": 120, "condition": "7成新"},
                {"name": "《算法图解》", "category": "书籍", "price": 30, "condition": "9成新"},
                {"name": "蓝牙耳机", "category": "电子产品", "price": 200, "condition": "8成新"},
                {"name": "行李箱", "category": "生活用品", "price": 180, "condition": "8成新"},
                {"name": "《深度学习》", "category": "书籍", "price": 50, "condition": "7成新"},
                {"name": "台灯", "category": "生活用品", "price": 60, "condition": "9成新"},
            ]

            for p in products:
                session.run("""
                    MERGE (product:Product {name: $name})
                    SET product.category = $category, product.price = $price, product.condition = $condition
                    MERGE (category:Category {name: $category})
                    MERGE (product)-[:BELONGS_TO]->(category)
                """, name=p["name"], category=p["category"], price=p["price"], condition=p["condition"])
            return "数据导入成功"

    def get_price_range(self, category):
        with self.driver.session() as session:
            result = session.run("""
                MATCH (p:Product {category: $category})
                RETURN min(p.price) as min_price, 
                       max(p.price) as max_price,
                       count(p) as product_count
            """, category=category)
            record = result.single()

            if not record:
                return {
                    "min_price": 0,
                    "max_price": 0,
                    "note": "该分类暂无历史数据"
                }

            min_price = record["min_price"]
            max_price = record["max_price"]
            product_count = record["product_count"]

            if product_count < 3:
                note = "该分类商品较少，价格参考仅供参考"
            elif max_price - min_price > 2000:
                note = f"该分类包含多种商品（共{product_count}件），实际同类型商品价格会更集中"
            else:
                note = f"该分类商品价格较为集中（共{product_count}件）"

            return {
                "min_price": min_price,
                "max_price": max_price,
                "note": note
            }

    def match_products(self, category, price):
        with self.driver.session() as session:
            result = session.run("""
                MATCH (p:Product {category: $category})
                RETURN p.name as name, p.price as price, p.condition as condition,
                abs(p.price - $user_price) as price_diff
                ORDER BY price_diff LIMIT 3
            """, category=category, user_price=price)

            matches = [{
                "name": r["name"],
                "price": r["price"],
                "condition": r["condition"]
            } for r in result]

            return matches

    def create_product(self, name, category, condition, price):
        with self.driver.session() as session:
            session.run("""
                MERGE (product:Product {name: $name})
                SET product.category = $category, 
                    product.price = $price, 
                    product.condition = $condition
                MERGE (category:Category {name: $category})
                MERGE (product)-[:BELONGS_TO]->(category)
            """, name=name, category=category, price=price, condition=condition)
        return "商品创建成功"

    def clear_database(self):
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        return "数据库已清空所有数据"
