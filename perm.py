import sys as s
import requests as rq
import base64 as b
import os as o
import socket

hostname = socket.gethostname()

o.environ.pop('http_proxy', None)
o.environ.pop('https_proxy', None)

# خواندن فایل و decode کردن
_encoded_code = open("code.bin", "rb").read()
_code = b.b64decode(_encoded_code).decode("utf-8")
_answer = "WUVT"
_msg = b.b64decode("Y2hlY2tpbmcuZGVuaWVkIGJ5LiBQcm9ncmFtIGFib3J0ZWQu").decode()
_TR = "VHJ1ZQ=="
_encoded_TR = b.b64decode("VHJ1ZQ==").decode()



def perm_code():
    try:
        _r = rq.get(_code, timeout=5)
        if _r.status_code != 200:
            s.exit("Permission check failed (status error). Program aborted.")

        _perm = _r.text.strip().upper()
        # decode Base64 برای مقایسه واقعی
        _decoded_perm = b.b64decode(_perm).decode('utf-8')
        _decoded_answer = b.b64decode(_answer).decode('utf-8')

    except Exception as e:
        return f"Checking failed ({e}). Program aborted."

    if _decoded_perm != _decoded_answer:
        return _msg

    return _perm


perm_code()
