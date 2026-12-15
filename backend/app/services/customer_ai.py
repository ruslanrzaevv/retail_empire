"""Optional LLM-generated NPC character/dialogue. Never touches prices or stock."""
import json, logging, os
import httpx
log=logging.getLogger(__name__)

def enrich_customers(baskets):
    key=os.getenv('OPENAI_API_KEY','').strip()
    if not key or not baskets: return {}
    try:
        response=httpx.post('https://api.openai.com/v1/chat/completions',headers={'Authorization':f'Bearer {key}'},json={
            'model':os.getenv('OPENAI_MODEL','gpt-4o-mini'),
            'response_format':{'type':'json_object'},
            'messages':[{'role':'system','content':'Ты создаёшь вымышленных покупателей для игры. Верни JSON {"customers":[{"id":1,"name":"Анна","personality":"Спешит домой","greeting":"Добрый день!"}]}. Один объект на каждый переданный id. Русский язык. greeting — короткое приветствие без названий и количества товаров; ассортимент уже определён сервером. Не добавляй иных полей.'},{'role':'user','content':json.dumps(baskets,ensure_ascii=False)}],
            'max_tokens':2500},timeout=httpx.Timeout(6.0,connect=3.0))
        response.raise_for_status()
        data=json.loads(response.json()['choices'][0]['message']['content'])
        result={}
        allowed={x['id'] for x in baskets}
        for row in data['customers']:
            if not isinstance(row,dict) or type(row.get('id')) is not int or row['id'] not in allowed: continue
            fields={k:row.get(k) for k in ('name','personality','greeting')}
            if all(isinstance(v,str) and 0<len(v.strip())<=limit for v,limit in zip(fields.values(),(40,80,140))):
                result[row['id']]={k:v.strip() for k,v in fields.items()}
        return result
    except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        log.warning('Customer AI unavailable; using local NPCs.')
        return {}
