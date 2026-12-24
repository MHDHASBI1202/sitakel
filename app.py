import sys
from pathlib import Path
import socket
import subprocess
import atexit
from urllib.request import urlopen

if __name__ == '__main__':
    try:
        with socket.create_connection(('127.0.0.1', 5051), timeout=1):
            pass
    except OSError:
        pass
    else:
        try:
            with urlopen('http://127.0.0.1:5051/', timeout=3) as response:
                if b'SITAKEL' in response.read(8192):
                    print('SITAKEL sudah berjalan. Buka http://127.0.0.1:5051/')
                    sys.exit(0)
        except OSError:
            pass
        sys.exit('Port 5051 sedang digunakan aplikasi lain.')

sys.path.insert(0,str(Path(__file__).resolve().parent/'.packages'))
from backend.api import app

if __name__ == '__main__':
    app.config['SESSION_COOKIE_NAME']='sitakel_react'
    chatbot=Path(__file__).resolve().parent/'chatbot'
    interpreter=chatbot/'.venv/Scripts/python.exe'
    if interpreter.exists() and (chatbot/'models/sitakel.tar.gz').exists():
        try:
            with socket.create_connection(('127.0.0.1',5056),timeout=1):
                pass
        except OSError:
            with (chatbot/'worker.log').open('w',encoding='utf8') as output:
                worker=subprocess.Popen([interpreter,'worker.py'],cwd=chatbot,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),
                    stdout=output,stderr=subprocess.STDOUT)
                atexit.register(worker.terminate)
    app.run(host='127.0.0.1',port=5051)
