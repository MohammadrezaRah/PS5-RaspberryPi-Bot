import cv2
import numpy as np
import pyautogui
import pytesseract
import langid
from googletrans import Translator
import sys as s
import os
import time
import socket
import re
import jdatetime

from plyer import notification

# مسیر نصب Tesseract
import login
import perm_de
from perm import perm_code

perm_de.main()
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
_TRUE_enc = "VHJ1ZQ=="
_answer = "WUVT"
(lambda r: s.exit(-24) if r == _TRUE_enc else None)(perm_code())


def read_config(path="IP_PORT.txt"):
    with open(path, "r") as f:
        data = f.read().strip()
    host, port = data.split(":")
    return host, int(port)


HOST, PORT = read_config()



def send_command(cmd):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        s.sendall(cmd.encode())


def send(how=str(), button=str(), msec=0.2, msec_re=0.2):
    if "hold" in how.lower():
        send_command(f"HOLD {button}")
        time.sleep(msec_re)
        send_command("RELEASE")
        time.sleep(msec)
    elif "press" in how.lower():
        send_command(f"press {button}")
        time.sleep(0.5)
        send_command("RELEASE")
        time.sleep(0.5)
    return



def write(txt):

    directory = "./checklist/LOGIN"
    today = jdatetime.datetime.now().strftime("%Y-%m-%d")
    input_file = f"{directory}/{today}.txt"

    with open(input_file, "r", encoding="utf-8") as t:
        lines = t.readlines()

    if not lines:
        print("Input file is empty!")
        return
    else:
        first_line = lines[-1].strip()

        username = first_line.split(":")[0]

        safe_name = re.sub(r'[^a-zA-Z0-9@._-]', '_', username)


    directory = f"./checklist/LOGIN"
    os.makedirs(directory, exist_ok=True)


    login_file = f"./{directory}/{safe_name}.txt"

    if not os.path.exists(login_file):
        with open(login_file, "w", encoding="utf-8") as t:
            pass

    with open(login_file, "a", encoding="utf-8") as t:
        if "address" in txt.lower() or "city" in txt.lower():
            t.write("EMAIL:PASS-->" + first_line + "\n\n")
        t.write(txt + "\n")


def is_text_present(tran=True):
    save_image = False

    # 1) اسکرین شات
    shot = pyautogui.screenshot()
    img = cv2.cvtColor(np.array(shot), cv2.COLOR_RGB2BGR)

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # languages = 'eng+fas+ara+deu+fra'
    if tran is True:
        languages = 'eng+ara+deu+fra'
        custom_config = f'--oem 3 --psm 6 -l {languages}'
        text = pytesseract.image_to_string(gray, config=custom_config)
    else:
        custom_config = f'--oem 3 --psm 6'
        text = pytesseract.image_to_string(gray, config=custom_config)



    # 4) ذخیره تصویر اختیاری
    if save_image:
        cv2.imwrite("something.png", annotated)

    if text.strip():
        if tran is True:
            lang, confidence = langid.classify(text)
            print("Translating")
            translator = Translator()
            translate = translator.translate(text, dest='en')
            if hasattr(translate, 'text'):
                return text, lang, translate.text

        else:
            lang = "en"
            translate = "No need to translate"
            if hasattr(text, 'text'):
                return text.text, lang, translate

        return text, lang, translate

    else:
        lang, confidence, translate = None, None, None
        return text, lang, translate


def is_card_found(crop_size=400):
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

    card_found = False
    for i, word in enumerate(data['text']):
        if ("default" in word.lower() or "standard" in word.lower()) and "expired" not in word.lower():
            x, y, w_, h_ = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
            cv2.rectangle(annotated, (x, y), (x + w_, y + h_), (0, 255, 0), 2)
            card_found = True

    if save_image:
        cv2.imwrite("creditcard.png", annotated)

    return card_found


def transactions():
    last_used_list = []
    used_true = []
    unchanged_count = 0

    while True:
        list_1 = []
        txt, language, translated = is_text_present(False)
        lines = [line.strip() for line in txt.strip().split("\n") if line.strip()]

        for line in lines:
            date_match = re.search(r'\d{1,2}/\d{1,2}/\d{4}', line)
            amount_match = re.search(r'\$(\d+(?:\.\d+)?)', line)

            date = date_match.group(0) if date_match else None
            amount = float(amount_match.group(1)) if amount_match else None
            if date is not None:
                list_1.append(f"{date}:{amount}")


        if len(last_used_list) != 0:
            if last_used_list[0] == list_1[0] and last_used_list[len(last_used_list) - 1] == list_1[len(list_1) - 1]:
                print("repeated")
                if language != "en":
                    text, language, translated = is_text_present(True)
                    if "no transactions" in translated:
                        write("NO TRANSACTION")
                        return False
                unchanged_count += 1
        else:
            print("not repeated")
            unchanged_count = 0

        if unchanged_count >= 2:
            print("Done")
            return False
        last_used_list = list_1


        for line in lines:
            line = line.replace(",", ".")
            if "pius" in line.lower():
                line = line.replace("Pius", "Plus")
                line = line.replace("PIUS", "Plus")


            if "$" in line and "0.00" not in line and "playstation plus" not in line.lower() and \
                    line not in used_true:

                print(f"✅ {line}")
                write(line)
                used_true.append(line)

            elif line in used_true:
                print("❌ Already Added")
            elif "playstation plus" in line.lower():
                print("❌ PlayStation Plus in text")
            elif "$" in line and "0.00" in line:
                print("❌ Amount is ZERO")
            elif "no transactions" in line.lower():
                write("NO TRANSACTION")
                return False

            else:
                print("❌ No Amount")

        for i in range(10):
            send("hold", "down", 0.05, 0.1)


def capture():
    txt, lang, translate = is_text_present(True)
    print("DETECTING")
    # print(txt)
    if lang != "en":
        text = translate
        # print("not en")

    else:
        text = txt
        # print("en")

    print(lang)



    if "Secure Your Account" in text and "Login Passcode" in text:

        send("HOLD", "down")
        send("HOLD", "down")

        send("HOLD", "enter")

        return True

    elif "is this you" in text.lower():
        send("HOLD", "enter")

        return True

    elif "You've successfully signed in" in text\
            or "Update Your Account" in text:

        print("ACCOUNT LOGGED IN Successfully!!")

        # ارسال نوتیفیکیشن
        notification.notify(
            title="PS5 Bot",
            message="✅ ACCOUNT LOGGED IN Successfully!!",
            timeout=10  # نمایش به مدت 10 ثانیه
        )

        send("HOLD", "enter")

        return True

    elif "Welcome" in text and "Games" in text and "Media" in text or\
            ("Games" in text and "Media" in text) and "PlayStation Store" not in text:

        print("Main Page")

        # send("HOLD", "enter", 0.7)

        send("press", "pause")
        time.sleep(1)

        send("HOLD", "up")

        for i in range(3):
            send("HOLD", "right", 0.05)

        send("HOLD", "enter", 0.7)

        send("HOLD", "down")
        send("HOLD", "enter")

        address = False

        for i in range(10):
            print(i)

            txt = is_text_present(False)[0].lower()

            if "not signed in" in txt:
                print("NOT SIGNED IN")
                write("NOT SIGNED IN")
                return False

            if txt.strip() and "address" in txt and "account" in txt:
                print("Going to Address")
                send("HOLD", "right")
                for t in range(4):
                    send("HOLD", "down", 0.05, 0.1)
                send("HOLD", "enter")

                for q in range(10):
                    time.sleep(1)
                    txt = is_text_present(False)[0].lower()
                    if txt.strip() and "city" in txt and "state or province" in txt:
                        city = None
                        state = None

                        lines = [l.strip().lower() for l in txt.splitlines() if l.strip()]
                        for i, line in enumerate(lines):
                            if line == "city" and i + 1 < len(lines):
                                city = lines[i + 1].split()[0]  # فقط اولین کلمه
                            if "state" in line and "province" in line and i + 1 < len(lines):
                                state = lines[i + 1].split()[0]  # فقط اولین کلمه

                        if city is not None and state is not None:
                            print("City:", city)
                            print("State:", state)
                            address = True
                            write(f"Address --> (State: {str(state).upper()} & City: {str(city).upper()})")
                            break

                    elif "sign in manually" in txt:
                        break

                    if i == 9:
                        print("address not found")
                        address = True
                        break


            if address is True:
                break
            if i == 9:
                print("address not found")
            time.sleep(1)

        if address is False:
            write("No Address")
        send("hold", "esc")
        send("HOLD", "up")

        send("HOLD", "enter", 0.7)
        send("HOLD", "enter")

        return True


    elif "who's using this" in text.lower():

        send("HOLD", "right")
        send("HOLD", "enter")

        return True

    elif "PlayStation Store" in text and "Games" in text and "Media" in text:
        print("PlayStation Store Found")

        send("press", "pause")
        send("HOLD", "right")

        return True

    elif "playstation store" in text.lower() and \
            ("latest" in text.lower() or "popular games" in text.lower() or "miss it" in text.lower()):

        print("Going to Cards")
        send("HOLD", "up")

        send("press", "right")
        send("HOLD", "right")

        send("HOLD", "enter")
        send("HOLD", "enter")

        return True

    elif "Can't load" in text and "Something went wrong" in text:
        print("Can't Load")

        send("HOLD", "esc", 0.5, 0.5)
        send("HOLD", "right")

        return True

    elif "show assessments" in text.lower() and "health" in text.lower():
        send("HOLD", "enter")

        return True

    elif "payment methods" in text.lower() and "subscriptions" not in text.lower():
        card = is_card_found()
        if card:
            write("With_Card")
            print("Account has CARD")
        else:
            write("No_Card")
            print("No CARD")

        send("HOLD", "esc", 0.7)

        for i in range(5):
            send("HOLD", "down", 0.05, 0.1)

        send("HOLD", "enter", 0.7)

        return True


    elif "subscriptions" in text.lower() and "payment methods" not in text.lower():

        if "playstation plus" in text.lower():
            print("playstation plus")
            send("HOLD", "enter")
            return True

        else:
            write("No_PLUS")
            print("no plus subscription")

            send("HOLD", "esc", 0.7)


            for i in range(3):
                send("HOLD", "up", 0.05, 0.1)

            send("HOLD", "enter")
            return True

    elif "playstation plus" in text.lower() and "subscriptions" not in text.lower():
        if "subscribe is over" in text.lower():
            print("NO PLUS")
            write("No_PLUS")

        else:
            matches = re.search(r'(\w+)\s+PlayStation Plus', text)
            words_before = matches.group(1) if matches else None
            date_match = re.search(r'expiration date is ([\d/]+)', text, re.IGNORECASE)
            expiration_date = date_match.group(1) if date_match else None

            write(f"WITHPLUS::: {words_before} PlayStation Plus::: Expiration date: {expiration_date}")

        send("HOLD", "esc", 0.9)
        send("HOLD", "esc", 0.7)


        for i in range(3):
            send("HOLD", "up", 0.05, 0.1)

        send("HOLD", "enter")
        return True

    elif "remote play connected" in text.lower() and ("start" not in text.lower() or "date" not in text.lower()):
        email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
        has_email = bool(email_match)
        # email = email_match.group(0) if email_match else None
        if has_email:

            send("HOLD", "enter")
            return True
        else:
            return True

    elif "transactions" in text.lower() and ("start" in text.lower() or "date" in text.lower()):

        send("HOLD", "enter")

        for i in range(1):
            send("HOLD", "down", 0.05, 0.1)

        send("HOLD", "enter", 0.03)

        send("HOLD", "esc", 0.03)

        send("HOLD", "down", 0.1)
        send("HOLD", "down")


        send("HOLD", "enter", 0.03)

        write("\n\n\t\t>-------Transactions-------< \n")
        time.sleep(3)

        games = transactions()

        if games is False:
            send("press", "pause")
            time.sleep(1)
            send("HOLD", "up")
            for i in range(3):
                send("HOLD", "right", 0.05, 0.1)
            send("HOLD", "enter", 0.9)
            send("HOLD", "down")
            send("HOLD", "enter", 0.7)


            for i in range(10):
                text = is_text_present(False)
                if "address" in text.lower():
                    send("HOLD", "right", 0.5)
                    send("HOLD", "enter")

            return False



    else:
        return True


##############################################################
while True:
    cap = capture()
    if cap is False:
        break


# text, language, translated = is_text_present(True)
# print(text)
# print(translated)
# print(language)
