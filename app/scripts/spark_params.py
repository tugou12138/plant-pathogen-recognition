# -*- coding: utf-8 -*-
# FileName: spark_params.py
# Time : 2023/7/31 19:44
# Author: zzy

import base64
import hashlib
import hmac
from datetime import datetime
from time import mktime
from urllib.parse import urlparse, urlencode
from wsgiref.handlers import format_date_time

from app.scripts.load_config import load_configure

__spark = load_configure().get("SPARK")
# appid = "14770886"
# api_secret = "ZjUyZTczODgwMTQ3OGM1NTBiNDkwZGE5"
# api_key = "b6a1411125b6bbf1c675fbce38a60d8c"
# gpt_url = "ws://spark-api.xf-yun.com/v1.1/chat"


class Ws_Param(object):
    # 初始化
    def __init__(self, APPID, APIKey, APISecret, gpt_url):
        self.APPID = APPID
        self.APIKey = APIKey
        self.APISecret = APISecret
        self.host = urlparse(gpt_url).netloc
        self.path = urlparse(gpt_url).path
        self.gpt_url = gpt_url

    # 生成url
    def create_url(self):
        # 生成RFC1123格式的时间戳
        now = datetime.now()
        date = format_date_time(mktime(now.timetuple()))

        # 拼接字符串
        signature_origin = "host: " + self.host + "\n"
        signature_origin += "date: " + date + "\n"
        signature_origin += "GET " + self.path + " HTTP/1.1"

        # 进行hmac-sha256进行加密
        signature_sha = hmac.new(self.APISecret.encode('utf-8'), signature_origin.encode('utf-8'),
                                 digestmod=hashlib.sha256).digest()

        signature_sha_base64 = base64.b64encode(signature_sha).decode(encoding='utf-8')

        authorization_origin = f'api_key="{self.APIKey}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'

        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')

        # 将请求的鉴权参数组合为字典
        v = {
            "authorization": authorization,
            "date": date,
            "host": self.host
        }
        # 拼接鉴权参数，生成url
        url = self.gpt_url + '?' + urlencode(v)
        # 此处打印出建立连接时候的url,参考本demo的时候可取消上方打印的注释，比对相同参数时生成的url与自己代码生成的url是否一致
        return url


"""正确的
{'APPID': '14770886', 'APIKey': 'b6a1411125b6bbf1c675fbce38a60d8c', 'APISecret': 'ZjUyZTczODgwMTQ3OGM1NTBiNDkwZGE5', 'host': 'spark-api.xf-yun.com', 'path': '/v1.1/chat', 'gpt_url': 'ws://spark-api.xf-yun.com/v2.1/chat'}
"""
"""
{'APPID': '14770886', 'APIKey': 'ZjUyZTczODgwMTQ3OGM1NTBiNDkwZGE5', 'APISecret': 'b6a1411125b6bbf1c675fbce38a60d8c', 'host': 'spark-api.xf-yun.com', 'path': '/v1.1/chat', 'gpt_url': 'ws://spark-api.xf-yun.com/v2.1/chat'}
"""


def get_spark_url() -> tuple:
    """
    获取星火websocket链接的url
    :return:
    """
    ws_param = Ws_Param(*__spark.values())
    print(ws_param.__dict__)
    ws_url = ws_param.create_url()
    return ws_url, __spark["APPID"]
