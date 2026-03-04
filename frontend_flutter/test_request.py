
import urllib.request as r
import json
import sys

print('Sending request...')
req = r.Request('http://127.0.0.1:9000/chat', 
                data=json.dumps({'message':'???? kal ?? ??? 5 ticket chahiye', 'user_id':1}).encode('utf-8'), 
                headers={'Content-Type': 'application/json'})

try:
    response = r.urlopen(req, timeout=5)
    print(response.read().decode('utf-8'))
except Exception as e:
    print('Failed:', e)

