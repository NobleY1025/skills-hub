"""Private, on-demand Eastmoney integration. No auto-login, polling or retries."""
import argparse
import ctypes as ct
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

AUTH = 'https://ai-saas.eastmoney.com/api/auth/token/'
MCP = 'https://mxapi.eastmoney.com/mxds/mcp'
SERVICE = b'cn-stock-fund-brief.eastmoney.mx'
ACCOUNT = b'EM_API_KEY'
PENDING = Path.home() / 'Library' / 'Caches' / 'cn-stock-fund-brief' / 'mx-pending.json'
ZONE = dt.timezone(dt.timedelta(hours=8))
TOOLS = {
    'stock': 'mx_ashare_finance_data', 'fund': 'mx_fund_finance_data',
    'index': 'mx_index_block_finance_data', 'news': 'mx_finance_search_news',
    'notice': 'mx_finance_search_notice',
}
MAX_BYTES = 4_000_000

class Unavailable(Exception):
    pass

def valid_key(value):
    if not isinstance(value, str) or not re.fullmatch(r'[!-~]{8,4096}',value.strip()):
        raise Unavailable('invalid_credential')
    return value.strip()

def keychain(new=None):
    if sys.platform != 'darwin':
        if new is None:
            return None
        raise Unavailable('macos_keychain_required')
    lib = ct.CDLL('/System/Library/Frameworks/Security.framework/Security')
    args = (None, len(SERVICE), SERVICE, len(ACCOUNT), ACCOUNT)
    lib.SecKeychainSetUserInteractionAllowed(False)
    if new is not None:
        secret = valid_key(new).encode('ascii')
        rc = lib.SecKeychainAddGenericPassword(*args,len(secret),secret,None)
        if rc != 0:
            raise Unavailable('keychain_write_failed_or_already_exists')
        return
    size, ptr = ct.c_uint32(), ct.c_void_p()
    rc = lib.SecKeychainFindGenericPassword(*args,ct.byref(size),ct.byref(ptr),None)
    if rc == -25300:
        return None
    if rc != 0:
        raise Unavailable('keychain_locked_or_permission_denied')
    try:
        return valid_key(ct.string_at(ptr,size.value).decode('ascii'))
    finally:
        lib.SecKeychainItemFreeContent(None,ptr)

def credential():
    if os.environ.get('EM_API_KEY','').strip():
        return valid_key(os.environ['EM_API_KEY'])
    return keychain()

class StayOnHost(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def post(url, obj, headers=None):
    if url not in (AUTH+'create', AUTH+'result', MCP):
        raise Unavailable('unexpected_endpoint')
    request = urllib.request.Request(url,json.dumps(obj,ensure_ascii=False).encode(),
        {'Content-Type':'application/json', **(headers or {})},method='POST')
    try:
        with urllib.request.build_opener(StayOnHost).open(request, timeout=22) as res:
            session = res.headers.get('Mcp-Session-Id')
            if session and not re.fullmatch(r'[!-~]{1,512}',session):
                raise Unavailable('invalid_session')
            if res.status in (202,204) and 'id' not in obj:
                return {}, session
            if res.headers.get_content_type() == 'text/event-stream':
                chunk, size = [], 0
                for part in res:
                    size += len(part)
                    if size > MAX_BYTES:
                        raise Unavailable('result_too_large')
                    if part.startswith(b'data:'):
                        chunk.append(part[5:].strip())
                    if not part.strip() and chunk:
                        event = json.loads(b'\n'.join(chunk))
                        if event.get('id') == obj.get('id'):
                            return event, session
                        chunk=[]
                raise Unavailable('incomplete_stream')
            raw = res.read(MAX_BYTES+1)
            if len(raw)>MAX_BYTES:
                raise Unavailable('result_too_large')
            if not raw and 'id' not in obj:
                return {}, session
            return json.loads(raw),session
    except urllib.error.HTTPError as e:
        raise Unavailable('http_'+str(e.code)) from None

def auth(action,body):
    answer,_=post(AUTH+action,body)
    if answer.get('code') not in (None,0,'0',200,'200') or not isinstance(answer.get('data'),dict):
        raise Unavailable('auth_unavailable')
    return answer['data']

def pending():
    if not PENDING.exists():
        return None
    if PENDING.is_symlink() or PENDING.stat().st_uid != os.getuid() or PENDING.stat().st_mode & 0o077:
        raise Unavailable('insecure_pending_file')
    record = json.loads(PENDING.read_bytes())
    if record.get('expiresAt',0) <= time.time():
        PENDING.unlink()
        return None
    return record

def login(command):
    key = credential()
    if key:
        return {'status':'credential_present','verified':False}
    record = pending()
    if command=='status':
        return {'status':'pending' if record else 'not_authorized','verified':False}
    if command=='authorize':
        if not record:
            PENDING.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            if PENDING.parent.is_symlink() or PENDING.parent.stat().st_mode & 0o077 or PENDING.parent.stat().st_uid!=os.getuid():
                raise Unavailable('insecure_cache')
            data=auth('create',{'clientId':'mx-finance-search'})
            url=urlsplit(data['authUrl'])
            if url.scheme!='https' or url.netloc not in ('dl.dfcfs.com','ai-saas.eastmoney.com','ai.eastmoney.com') or not data.get('token'):
                raise Unavailable('unexpected_authorization_link')
            record={'token':data['token'],'authUrl':data['authUrl'],'expiresAt':int(time.time())+int(data.get('expiresIn',2592000))-5}
            with PENDING.open('x') as dest:
                json.dump(record,dest)
        swift=Path(__file__).with_name('show.swift')
        result=subprocess.run(['/usr/bin/swift',str(swift),str(PENDING)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        if result.returncode:
            raise Unavailable('local_qr_display_failed')
        return {'status':'qr_closed_use_finish_after_confirmation'}
    if not record:
        raise Unavailable('authorization_required')
    data=auth('result',{'token':record['token']})
    if data.get('state')=='pending':
        return {'status':'pending'}
    if data.get('state')=='invalid':
        PENDING.unlink()
        raise Unavailable('authorization_expired')
    if data.get('state')!='done':
        raise Unavailable('authorization_incomplete')
    new=valid_key(data.get('apiKey'))
    keychain(new)
    if keychain()!=new:
        raise Unavailable('keychain_verify_failed')
    PENDING.unlink()
    return {'status':'authorization_saved','storage':'macOS Keychain'}

def send_mcp(method,params,headers,request_id):
    body={'jsonrpc':'2.0','method':method,'params':params}
    if request_id is not None:
        body['id']=request_id
    reply,session=post(MCP,body,headers)
    if session:
        headers['Mcp-Session-Id']=session
    if request_id is None:
        return {}
    if reply.get('id')!=request_id or reply.get('error') or not isinstance(reply.get('result'),dict):
        raise Unavailable('mcp_response_error')
    return reply['result']

def connect(key):
    headers={'Accept':'application/json, text/event-stream','em_api_key':key}
    info=send_mcp('initialize',{'protocolVersion':'2025-06-18','capabilities':{},
        'clientInfo':{'name':'cn-stock-fund-brief','version':'1.1.0'}},headers,1)
    protocol=info.get('protocolVersion')
    if not isinstance(protocol,str) or not re.fullmatch(r'20\d\d-\d\d-\d\d',protocol):
        raise Unavailable('invalid_protocol')
    headers['Mcp-Protocol-Version']=protocol
    send_mcp('notifications/initialized',{},headers,None)
    listing=send_mcp('tools/list',{},headers,2)
    known={i.get('name') for i in listing.get('tools',[]) if isinstance(i,dict)}
    available=[k for k,n in TOOLS.items() if n in known]
    if not available:
        raise Unavailable('no_compatible_tools')
    return headers,available

def safe_question(raw):
    question=raw.strip()
    blocked=r'账户|账号|资金量|我持|成本价|手机号|身份证|验证码|密码|密钥|API.?KEY|TOKEN|https?:|下单|充值|付费|扣费|自选|购买|订阅|交易指令|港股|港交所|美股|美市|跨境|海外|QDII|[0-9]{9,}|[A-Z0-9_-]{16,}'
    if not 2<=len(question)<=160 or re.search(blocked,question,re.I) or any(ord(c)<32 for c in question):
        raise Unavailable('only_short_domestic_public_questions')
    return question

def fetch(kind,question=None,free_day=None,allow_gift=False):
    if kind!='probe':
        if allow_gift is not True:
            raise Unavailable('points_disabled_use_public')
        if kind not in TOOLS or free_day!=dt.datetime.now(ZONE).date().isoformat():
            raise Unavailable('free_only_not_confirmed_use_public')
        question=safe_question(question)
    key=credential()
    if not key:
        raise Unavailable('authorization_required')
    headers,available=connect(key)
    if kind=='probe':
        return {'status':'tools_listed','available':available,'data_queries':0,
                'free_allowance':'not_verified'}
    if kind not in available:
        raise Unavailable('requested_tool_unavailable')
    result=send_mcp('tools/call',{'name':TOOLS[kind],'arguments':{'query':question}},headers,3)
    if result.get('isError'):
        raise Unavailable('tool_error_no_retry')
    content=[item['text'] for item in result.get('content',[]) if item.get('type')=='text' and item.get('text')]
    if not content and result.get('structuredContent'):
        content=[json.dumps(result['structuredContent'],ensure_ascii=False)]
    if not content:
        raise Unavailable('empty_result')
    full='\n'.join(content)
    if key in full or any(x and x in full for x in [headers.get('Mcp-Session-Id')]) or re.search('api[_ -]?key|authorization:|bearer |access[_ -]?token',full,re.I):
        raise Unavailable('credential_like_content_blocked')
    if re.search('积分不足|余额不足|积分已用完|充值|开通会员|开通权限|购买套餐|扣费失败|超出限额|额度不足|insufficient|quota exceeded|payment required',full,re.I):
        raise Unavailable('quota_or_paid_access_required')
    if re.search('未授权|登录失效|鉴权失败|无权限|调用频繁|无权访问|invalid key|unauthorized|rate limit',full,re.I):
        raise Unavailable('auth_or_limit_error')
    for item in content:
        try:
            obj=json.loads(item)
        except ValueError:
            continue
        if isinstance(obj,dict):
            if obj.get('code') not in (None,0,'0',200,'200') or obj.get('error') or ('data' in obj and not obj.get('data')):
                raise Unavailable('empty_or_business_error')
    return {'status':'result_requires_source_check','provider':'东方财富妙想','tool':TOOLS[kind],
            'retrieved_at':dt.datetime.now(ZONE).isoformat(timespec='seconds'),
            'truncated':len(full)>30000,'content':full[:30000]}

def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['status','authorize','finish','probe','query'])
    parser.add_argument('kind',nargs='?',choices=sorted(TOOLS))
    parser.add_argument('--allow-gift-points-once',action='store_true',
                        help='Requires explicit, fresh consent for one use of gift points.')
    parser.add_argument('--verified-free-date',metavar='YYYY-MM-DD',
                        help='Only if free-only entitlement for this request has been verified.')
    args=parser.parse_args()
    if args.action=='query':
        if not args.allow_gift_points_once:
            raise Unavailable('points_disabled_use_public')
        if not args.kind or not args.verified_free_date:
            raise Unavailable('free_only_not_confirmed_use_public')
        return fetch(args.kind,sys.stdin.read(1000),args.verified_free_date,args.allow_gift_points_once)
    if args.kind or args.verified_free_date or args.allow_gift_points_once:
        raise Unavailable('unexpected_arguments')
    if args.action=='probe':
        return fetch('probe')
    return login(args.action)

if __name__=='__main__':
    try:
        print(json.dumps(main(),ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({'status':'unavailable','reason':str(exc) if isinstance(exc,Unavailable) else 'connection_or_format_error','fallback':'public'}))
        sys.exit(2)
