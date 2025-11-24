# import os
# import dashscope
# from dotenv import load_dotenv
#
# load_dotenv()  # 加载 DASHSCOPE_API_KEY
#
# class LLMService:
#     def __init__(self):
#         # 关键：确保 API 密钥正确加载
#         self.api_key = os.getenv("DASHSCOPE_API_KEY")
#         if not self.api_key:
#             raise ValueError("请在 .env 中配置 DASHSCOPE_API_KEY")
#         dashscope.api_key = self.api_key
#
#     def generate_description(self, name: str, condition: str, price_range: dict,user_price) -> str:
#         """生成商品描述：基于名称、成色、价格区间"""
#         # 1. 构造 prompt
#         min_price = price_range.get("min_price", 0)
#         max_price = price_range.get("max_price", 0)
#         prompt = f"""
#         你是校园二手交易平台的描述生成助手，请根据以下信息为商品写一段吸引人的描述：
#         - 商品名称：{name}
#         - 成色：{condition}
#         - 同类商品价格区间：{user_price}左右波动
#         要求：
#         1. 突出商品性价比（结合价格区间）；
#         2. 描述简洁明了，符合学生群体需求；
#         3. 语气友好，鼓励交易。
#         示例输出：
#         "9成新 iPhone13 转让！功能完好，外观无划痕，同类商品价格在 3100-3800 元，现低价 2500 元出，先到先得～"
#         """
#
#         # 2. 调用 DashScope
#         try:
#             response = dashscope.Generation.call(
#                 model='qwen-turbo',
#                 prompt=prompt,
#                 result_format='text',
#                 temperature=0.7,
#                 top_p=0.8
#             )
#             if response.status_code == 200 and response.output:
#                 return response.output.text.strip()
#             else:
#                 print(f"LLM 生成失败：{response.code} - {response.message}")
#                 return "商品描述生成失败，请稍后重试"
#         except Exception as e:
#             print(f"LLM 调用异常：{str(e)}")
#             return "商品描述生成异常，请检查配置"
#
#
# # 关键修改：创建一个实例，供 main.py 直接导入使用
# llm_service = LLMService()
# 新代码
import dashscope
import os


class LLMService:
    def __init__(self):
        self.api_key = os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            raise ValueError("DASHSCOPE_API_KEY 环境变量未配置")
        dashscope.api_key = self.api_key

    def generate_description(self, name, condition, price_range, user_price):
        prompt = f"""
        请为校园二手交易平台的商品生成一段吸引人的描述。

        商品信息：
        - 名称：{name}
        - 成色：{condition}
        - 卖家期望价格：{user_price}元
        - 同类商品历史价格范围：{price_range['min_price']}-{price_range['max_price']}元

        要求：
        1. 突出商品特点和优势
        2. 说明成色状况
        3. 价格合理性说明
        4. 适合校园使用的场景
        5. 语言亲切活泼，吸引学生买家

        请生成一段80-120字的商品描述：
        """

        try:
            response = dashscope.Generation.call(
                model='qwen-turbo',
                prompt=prompt,
                seed=1234,
                top_p=0.8
            )

            if response.status_code == 200:
                return response.output.text
            else:
                return f"AI描述生成失败，错误码：{response.status_code}"

        except Exception as e:
            return f"AI服务暂时不可用：{str(e)}"