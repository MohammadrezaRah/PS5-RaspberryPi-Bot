import time

import cv2
import sys
import numpy as np
import pyautogui
import pytesseract
import langid
from googletrans import Translator




# مسیر نصب Tesseract
import perm_de
perm_de.main()
from perm import perm_code
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
_TRUE_enc = "VHJ1ZQ=="
(lambda r: sys.exit(-22) if r == _TRUE_enc else None)(perm_code())



def is_text_present():
    save_image = False

    # 1) اسکرین شات
    shot = pyautogui.screenshot()
    img = cv2.cvtColor(np.array(shot), cv2.COLOR_RGB2BGR)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    custom_config = f'--oem 3 --psm 6'
    text = pytesseract.image_to_string(gray, config=custom_config)

    # 4) ذخیره تصویر اختیاری
    if save_image:
        cv2.imwrite("something.png", annotated)

    return text




def is_add_user_present(crop_size=400):
    save_image = False

    shot = pyautogui.screenshot()
    img = cv2.cvtColor(np.array(shot), cv2.COLOR_RGB2BGR)
    h, w = img.shape[:2]

    # 2) کراپ وسط
    center_x, center_y = w // 2, h // 2
    x1 = max(center_x - crop_size // 2, 0)
    y1 = max(center_y - crop_size // 2, 0)
    x2 = min(center_x + crop_size // 2, w)
    y2 = min(center_y + crop_size // 2, h)
    crop = img[y1:y2, x1:x2]
    annotated = crop.copy()

    # 3) تشخیص متن
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    custom_config = r'--oem 3 --psm 6'
    data = pytesseract.image_to_data(gray, config=custom_config, output_type=pytesseract.Output.DICT)

    add_user_found = False
    for i, word in enumerate(data['text']):
        if "Add" in word or "User" in word:
            x, y, w_, h_ = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
            cv2.rectangle(annotated, (x, y), (x + w_, y + h_), (0, 255, 0), 2)
            add_user_found = True

    if save_image:
        cv2.imwrite("adduser.png", annotated)

    return add_user_found



