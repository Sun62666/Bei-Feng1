from kg_service import KGService
import json

kg_service = KGService()


def handler(request):
    if request.method == 'GET':
        try:
            params = request.get('queryStringParameters') or {}

            category = params.get('category')
            user_price = params.get('user_price')

            if not all([category, user_price]):
                return {
                    'statusCode': 400,
                    'headers': {
                        'Content-Type': 'application/json',
                        'Access-Control-Allow-Origin': '*'
                    },
                    'body': json.dumps({'error': '缺少必要参数'})
                }

            user_price = int(user_price)
            matches = kg_service.match_products(category, user_price)
            kg_service.close()

            return {
                'statusCode': 200,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                    'Access-Control-Allow-Headers': 'Content-Type'
                },
                'body': json.dumps({'matches': matches})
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
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': '方法不允许'})
        }
