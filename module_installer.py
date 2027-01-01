import subprocess
import sys
import os



os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)



subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])

subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "opencv-python"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "jdatetime"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "pyautogui"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "pytesseract"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "plyer"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "langid"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "googletrans==4.0.0-rc1"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "aiogram"])
subprocess.check_call([sys.executable, "-m", "pip", "install", "dotenv"])


import perm_de
perm_de.main()
from perm import perm_code
_TRUE_enc = "VHJ1ZQ=="
(lambda r: sys.exit(-23) if r == _TRUE_enc else None)(perm_code())
