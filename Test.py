try:
    import requests
    import sys as s
    import os
    import time
    import socket
    import jdatetime
    from plyer import notification
    from googletrans import Translator
    import langid
    import asyncio
    import threading

except ImportError:
    import module_installer

finally:
    import requests
    import sys as s
    import os
    import time
    import socket
    import jdatetime
    from plyer import notification
    from googletrans import Translator
    import langid
    import asyncio
    import threading



def read_config(path="IP_PORT.txt"):
    with open(path, "r") as f:
        data = f.read().strip()
    host, port = data.split(":")
    return host, int(port)


HOST, PORT = read_config()

print(f"Connecting to {HOST}:{PORT}")


def send_command(cmd):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            s.sendall(cmd.encode())
    except Exception as c:
        print(f"Raspberry is not Reachable: {c}")
        pass


def send(how=str(), button=str(), msec=0.2, msec_re=0.2):
    if "hold" in how.lower():
        send_command(f"HOLD {button}")
        time.sleep(msec_re)
        send_command("RELEASE")
        time.sleep(msec)
    elif "press" in how.lower():
        send_command(f"press {button}")
        time.sleep(0.6)
        send_command("RELEASE")
        time.sleep(0.5)
    return


# send("hold", "esc")
# send("hold", "up")
# send("hold", "right")
# send("hold", "right")
# send("hold", "right")
#
# send("hold", "enter")
send("press", "pause")
send("hold", "f3")
send("hold", "enter")


