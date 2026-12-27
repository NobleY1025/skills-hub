"""东方财富公开网页数据。无账户、无授权头、无落盘，拒绝重定向。"""
import datetime as dt
import html
import json
import math
import re
import sys
import urllib.request
import urllib.error

CN = dt.timezone(dt.timedelta(hours=8))
STOCK = r'sh(?:600|601|603|605|688|689)[0-9]{3}|sz(?:000|001|002|003|300|301)[0-9]{3}|bj920[0-9]{3}'
FUND = r'sh5[0-9]{5}|sz1[568][0-9]{4}'
LIMIT = 1024 * 1024


class StopRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def require(ok, message='来源数据缺失或格式不符'):
    if not ok:
        raise ValueError(message)


def get(url, fund=False, title=False):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36',
        'Referer': 'https://fund.eastmoney.com/' if fund else 'https://quote.eastmoney.com/'})
    with urllib.request.build_opener(StopRedirect()).open(req, timeout=10) as response:
        require(response.status == 200)
        raw = response.read(16384 if title else LIMIT + 1)
    require(len(raw) <= LIMIT, '来源数据过长')
    if title:
        return raw.decode('utf-8-sig', errors='ignore')
    doc = json.loads(raw.decode('utf-8-sig'))
    require(isinstance(doc, dict))
    return doc


def num(x, positive=False):
    if x is None or x in ('-', '--', ''):
        return None
    require(not isinstance(x, bool))
    value = float(x)
    require(math.isfinite(value) and (not positive or value > 0))
    return value


def check_name(name):
    require(isinstance(name, str) and 0 < len(name) <= 100 and name != '-')
    require(not re.search(r'QDII|港股|美股|跨境|纳指|纳斯达克|标普|恒生|日经|德国|海外|全球|道琼斯', name, re.I),
            '名称疑似含境外投向，本助手暂不处理')
    return name


def market(action, symbol):
    equity = bool(re.fullmatch(STOCK, symbol))
    require(equity or re.fullmatch(FUND, symbol), '需要交易所前缀和支持的股票或场内基金代码')
    code = symbol[2:]
    secid = ('1.' if symbol.startswith('sh') else '0.') + code
    output = dict(symbol=symbol, kind='股票' if equity else '场内基金')
    if action == 'quote':
        # 公共报价采用固定延时报价端点，不能承诺实时。
        url = 'https://push2delay.eastmoney.com/api/qt/stock/get?secid=' + secid + '&fields=f43,f57,f58,f59,f60,f86,f170&fltt=2'
        obj = get(url)
        data = obj.get('data')
        require(obj.get('rc') == 0 and isinstance(data, dict) and data.get('f57') == code, '代码或行情不可核实')
        ts = int(data['f86'])
        require(ts > 0)
        value = num(data.get('f43'), True)
        require(value is not None, '没有可用报价')
        output.update(name=check_name(data['f58']), as_of=dt.datetime.fromtimestamp(ts, CN).isoformat(),
                      price=value, prev_close=num(data.get('f60'), True), change_pct=num(data.get('f170')),
                      note='公开延时报价，时间为源端更新时间，非逐笔成交时间')
    else:
        url = ('https://push2his.eastmoney.com/api/qt/stock/kline/get?secid=' + secid +
               '&fields1=f1,f2,f3,f4,f5,f6&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61&klt=101&fqt=0&end=20500101&lmt=5')
        obj = get(url)
        data = obj.get('data')
        require(obj.get('rc') == 0 and isinstance(data, dict) and data.get('code') == code
                and str(data.get('market')) == secid[0], '代码或日线不可核实')
        bars = []
        for row in data['klines'][-5:]:
            v = row.split(',')
            day = dt.date.fromisoformat(v[0]).isoformat()
            require(not bars or day > bars[-1]['date'])
            prices = [num(i, True) for i in v[1:5]]
            require(None not in prices)
            bars.append(dict(date=day, open=prices[0], close=prices[1], high=prices[2], low=prices[3],
                             amount_cny=num(v[6]), change_pct=num(v[8])))
        require(bars, '无可用日线')
        output.update(name=check_name(data['name']), as_of=bars[-1]['date'], bars=bars,
                      note='最近至多五个交易日，不复权，当日数据可能未收盘')
    return dict(output, source=url)


def nav(code):
    page = 'https://fund.eastmoney.com/' + code + '.html'
    title = re.search(r'<title>\s*([^<>]+?)\(' + code + r'\)基金', get(page, True, True), re.I)
    require(title, '无法核对基金身份')
    name = check_name(html.unescape(title.group(1)).strip())
    url = 'https://api.fund.eastmoney.com/f10/lsjz?fundCode=' + code + '&pageIndex=1&pageSize=2'
    doc = get(url, True)
    require(doc.get('ErrCode') == 0, '净值接口异常')
    rows = []
    for item in doc['Data']['LSJZList'][:2]:
        require(str(item.get('NAVTYPE')) == '1', '非普通单位净值口径')
        day = dt.date.fromisoformat(item['FSRQ']).isoformat()
        value = num(item.get('DWJZ'), True)
        require(value is not None and (not rows or day < rows[-1]['date']))
        rows.append(dict(date=day, nav=value, change_pct=num(item.get('JZZZL'))))
    require(rows, '无可用净值')
    return dict(symbol=code, kind='公募基金净值', name=name, as_of=rows[0]['date'], rows=rows,
                source=url, identity=page, note='净值归属日，非实时价格。份额与投资范围须核对管理人资料')


def notice(code):
    require(any(re.fullmatch(STOCK, prefix + code) for prefix in ('sh', 'sz', 'bj')), '公告仅支持 A 股')
    url = 'https://np-anotice-stock.eastmoney.com/api/security/ann?sr=-1&page_size=2&page_index=1&ann_type=A&stock_list=' + code
    doc = get(url)
    require(doc.get('success') == 1, '公告接口异常')
    rows = []
    for item in doc['data']['list'][:2]:
        matches = [c for c in item['codes'] if c.get('stock_code') == code and 'A' in c.get('ann_type','').split(',')]
        article = item.get('art_code','')
        if not matches or not re.fullmatch(r'AN[0-9]+', article):
            continue
        title = item.get('title_ch') or item.get('title')
        require(isinstance(title, str) and title.strip())
        displayed = dt.datetime.fromisoformat(item['display_time'][:19]).replace(tzinfo=CN)
        rows.append(dict(name=check_name(matches[0]['short_name']), title=title[:300], display_time=displayed.isoformat(),
                         notice_date=dt.date.fromisoformat(item['notice_date'][:10]).isoformat(),
                         url='https://data.eastmoney.com/notices/detail/' + code + '/' + article + '.html'))
    require(rows, '未返回匹配的股票公告，不代表没有公告')
    return dict(symbol=code, kind='A股公告', as_of=max(i['display_time'] for i in rows), rows=rows, source=url,
                note='至多两条，展示时间不等同于首次披露，重大事项请复核交易所原文')


def main():
    require(len(sys.argv) == 3, '用法 public.py quote|bars|nav|notice 代码')
    action, code = sys.argv[1:]
    if action in ('quote', 'bars'):
        data = market(action, code.lower())
    else:
        require(action in ('nav', 'notice') and re.fullmatch('[0-9]{6}', code), 'nav 或 notice 需六位数字')
        data = nav(code) if action == 'nav' else notice(code)
    return dict(data, ok=True, provider='东方财富公开网页（非妙想）',
                retrieved_at=dt.datetime.now(CN).isoformat(timespec='seconds'))


if __name__ == '__main__':
    try:
        result = main()
    except urllib.error.HTTPError as exc:
        result = dict(ok=False, error='公开数据不可用，HTTP ' + str(exc.code))
    except ValueError as exc:
        result = dict(ok=False, error='公开数据不可用，' + (str(exc) if str(exc) and '\u4e00' <= str(exc)[0] <= '\u9fff' else '参数、日期或数据口径无效'))
    except Exception:
        result = dict(ok=False, error='网络异常或数据缺失，无法核实')
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if result['ok'] else 2)
