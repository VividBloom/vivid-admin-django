import hashlib
import logging
import os
import random
import time
import urllib.parse
from functools import reduce

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)

# Wbi 签名算法相关常量
mixinKeyEncTab = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49,
    33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40,
    61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11,
    36, 20, 34, 44, 52
]

class WbiSigner:
    @staticmethod
    def get_mixin_key(orig: str):
        """对 imgKey 和 subKey 进行字符顺序打乱编码"""
        return reduce(lambda s, i: s + orig[i], mixinKeyEncTab, "")[:32]

    @staticmethod
    def enc_wbi(params: dict, img_key: str, sub_key: str):
        """为请求参数进行 wbi 签名"""
        mixin_key = WbiSigner.get_mixin_key(img_key + sub_key)
        curr_time = round(time.time())
        params['wts'] = curr_time  # 添加 wts 字段
        params = dict(sorted(params.items()))  # 按照 key 重排参数
        
        # 过滤 value 中的 "!'()*" 字符
        query = urllib.parse.urlencode({
            k: ''.join(filter(lambda c: c not in "!'()*", str(v)))
            for k, v in params.items()
        })
        
        wbi_sign = hashlib.md5((query + mixin_key).encode()).hexdigest()
        params['w_rid'] = wbi_sign
        return params

class BilibiliAPI:
    BASE_URL = "https://api.bilibili.com"
    PASSPORT_URL = "https://passport.bilibili.com"
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    ]

    def __init__(self, sess_data=None, bili_jct=None):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": random.choice(self.USER_AGENTS),
            "Referer": "https://www.bilibili.com/",
        })
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        if sess_data:
            self.session.cookies.set("SESSDATA", sess_data)
        if bili_jct:
            self.session.cookies.set("bili_jct", bili_jct)

    def check_login_status(self):
        """
        检查登录状态
        :return: bool (True if logged in, False otherwise)
        """
        try:
            url = f"{self.BASE_URL}/x/web-interface/nav"
            resp = self.session.get(url, timeout=10)
            data = resp.json()
            # code=0 means success/logged in. -101 means not logged in.
            if data.get('code') == 0 and data.get('data', {}).get('isLogin'):
                return True
            return False
        except Exception as e:
            logger.error(f"Error checking login status: {e}")
            return False

    def exchange_oauth_code(self, code):
        """
        使用code换取token/cookies
        注意：这是根据用户描述实现的逻辑，实际B站OAuth可能需要clientId/secret签名
        """
        url = f"{self.PASSPORT_URL}/x/passport-login/oauth2/access_token"
        try:
            # 假设参数，实际可能需要 app_key, app_secret, sign 等
            data = {
                'code': code
            }
            resp = self.session.post(url, data=data, timeout=10)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.error(f"Failed to exchange oauth code: {e}")
            raise

    def get_nav_info(self):
        """获取导航栏用户信息，包含 wbi keys"""
        url = f"{self.BASE_URL}/x/web-interface/nav"
        resp = self.session.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data['code'] != 0:
            raise Exception(f"Failed to get nav info: {data['message']}")
        
        wbi_img = data['data']['wbi_img']
        img_key = wbi_img['img_url'].split('/')[-1].split('.')[0]
        sub_key = wbi_img['sub_url'].split('/')[-1].split('.')[0]
        return img_key, sub_key

    def get_video_info(self, bvid):
        """获取视频基本信息"""
        url = f"{self.BASE_URL}/x/web-interface/view"
        params = {'bvid': bvid}
        resp = self.session.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data['code'] != 0:
            raise Exception(f"Failed to get video info: {data['message']}")
        return data['data']

    def get_play_url(self, bvid, cid, qn=112):
        """
        获取视频流地址
        :param qn: Quality number, 112 for 1080P+
        """
        # 1. 获取 wbi keys
        try:
            img_key, sub_key = self.get_nav_info()
        except Exception as e:
            logger.warning(f"Failed to get wbi keys: {e}")
            raise

        # 2. 构造参数并签名
        params = {
            'bvid': bvid,
            'cid': cid,
            'qn': qn,
            'fnval': 16,  # 16 = DASH (requested by user)
            'fnver': 0,
            'fourk': 1,
        }
        signed_params = WbiSigner.enc_wbi(params, img_key, sub_key)
        
        # 3. 请求 playurl
        url = f"{self.BASE_URL}/x/player/wbi/playurl"
        resp = self.session.get(url, params=signed_params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data['code'] != 0:
            raise Exception(f"Failed to get play url: {data['message']}")
        return data['data']

    def check_url_validity(self, url):
        """校验链接有效性 (HEAD request)"""
        try:
            resp = self.session.head(url, timeout=5, allow_redirects=True)
            if resp.status_code == 200 and int(resp.headers.get('Content-Length', 0)) > 0:
                return True
            return False
        except Exception:
            return False

    def download_chunk(self, url, start, end, timeout=30):
        """下载单个分片"""
        headers = {'Range': f'bytes={start}-{end}'}
        resp = self.session.get(url, headers=headers, stream=True, timeout=timeout)
        resp.raise_for_status()
        return resp.content

    def get_file_size(self, url):
        """获取文件大小"""
        resp = self.session.head(url, timeout=10)
        if 'Content-Length' in resp.headers:
            return int(resp.headers['Content-Length'])
        return 0
