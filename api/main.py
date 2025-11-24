
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from api.kg_service import kg_service
from api.llm_service import llm_service # 后面会写
from contextlib import asynccontextmanager # 用于定义异步上下文管理器

# 定义 lifespan 事件（启动时执行 startup，关闭时执行 shutdown）
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 程序启动时执行（可选，这里无需额外操作）
    print("程序启动成功，Neo4j 驱动已初始化")
    yield  # 暂停，等待程序运行结束

    # 程序关闭时执行（原来的 shutdown 逻辑移到这里）
    print("程序正在关闭，释放 Neo4j 连接...")
    kg_service.close()  # 关闭 Neo4j 驱动
    print("Neo4j 连接已释放")
# 创建FastAPI应用
app = FastAPI(title="校园二手交易助手",lifespan=lifespan)

# 解决跨域问题（前端能调用后端接口）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有前端访问，简化配置
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# 新增：清空数据库接口（谨慎使用！）
@app.get("/api/clear_db")
def clear_database():
    return {"message": kg_service.clear_database()}

# 初始化接口：导入知识图谱数据（只需要调用1次）
@app.get("/api/init_kg")
def init_kg():
    return {"message": kg_service.import_products()}

# 1. 发布物品接口：返回价格参考+生成描述
@app.get("/api/publish")
def publish(
    name: str = Query(..., description="物品名称"),
    category: str = Query(..., description="分类：电子产品/书籍/生活用品"),
    condition: str = Query(..., description="成色：9成新/8成新/7成新"),
    user_price: int = Query(..., description="用户期望价格")
):
    # 1. 从知识图谱查价格区间
    price_range = kg_service.get_price_range(category)
    # 2. 调用大模型生成描述
    gen_description = llm_service.generate_description(name, condition, price_range,user_price)
    # 3. 新增：将商品写入Neo4j数据库
    kg_service.create_product(name, category, condition, user_price)
    # 4. 返回结果
    return {
        "price_reference": f"{price_range['min_price']}-{price_range['max_price']}元",
        "generated_description": gen_description,
        "note": price_range["note"],  # 新增返回区间说明
        "tip": "价格参考基于历史交易数据，可根据实际成色调整"
    }

# 2. 匹配物品接口：返回3个最优匹配
@app.get("/api/match")
def match(
    category: str = Query(..., description="分类：电子产品/书籍/生活用品"),
    user_price: int = Query(..., description="用户价格")
):
    matches = kg_service.match_products(category, user_price)
    return {"matches": matches}


# 运行后端（本地测试用）
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)