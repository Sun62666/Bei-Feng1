from kg_service import KGService
from llm_service import LLMService
import json

kg_service = KGService()
llm_service = LLMService()


def handler(request):
    if request.method == 'GET':
        try:
            # 从查询参数获取数据
            params = request.get('queryStringParameters') or {}

            name = params.get('name')
            category = params.get('category')
            condition = params.get('condition')
            user_price = params.get('user_price')

            if not all([name, category, condition, user_price]):
                return {
                    'statusCode': 400,
                    'headers': {
                        'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*'
                    },
                    'body': json.dumps({'error': '缺少必要参数'})
                }

            user_price = int(user_price)

            # 获取价格区间
            price_range = kg_service.get_price_range(category)

            # 生成描述
            gen_description = llm_service.generate_description(name, condition, price_range, user_price)

            # 创建商品
            kg_service.create_product(name, category, condition, user_price)
            kg_service.close()

            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type'
                },
                'body': json.dumps({
                    'price_reference': f"{price_range['min_price']}-{price_range['max_price']}元",
                    'generated_description': gen_description,
                    'note': price_range.get('note', ''),
                    'tip': '价格参考基于历史交易数据，可根据实际成色调整'
                })
            }

        except Exception as e:
            kg_service.close()
            return {
                'statusCode': 500,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': str(e)})
            }
    else:
        return {
            'statusCode': 405,
            'headers': {
                'Content-Type': 'application.json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': '方法不允许'})
        }
