from pathlib import Path
import subprocess
import secrets
import sys
import socket

ROOT = Path(__file__).resolve().parents[1]
bin_dir = ROOT/'database/node_modules/@embedded-postgres/windows-x64/native/bin'
data = ROOT/'instance/pgdata'
password = ROOT/'instance/pgpass'
port = 55439


def local_url():
    data.parent.mkdir(exist_ok=True)
    if not password.exists():
        if (data/'PG_VERSION').exists():
            raise RuntimeError('Pulihkan instance/pgpass dari cadangan database lokal.')
        password.write_text(secrets.token_hex(24), encoding='ascii')
    if not (data/'PG_VERSION').exists():
        subprocess.run([bin_dir/'initdb.exe','-D',data,'-U','sitakel','--locale=C',
                        '-E','UTF8','--auth=scram-sha-256','--pwfile',password],check=True)
    ctl = [bin_dir/'pg_ctl.exe','-D',data]
    try:
        with socket.create_connection(('127.0.0.1',port),timeout=1):
            pass
    except OSError:
        subprocess.run(ctl+['start','-w','-l',data.parent/'postgres.log',
                            '-o',f'-h 127.0.0.1 -p {port}'],check=True)
    return f'postgresql+psycopg://sitakel:{password.read_text().strip()}@127.0.0.1:{port}/postgres'


if __name__ == '__main__':
    if 'stop' in sys.argv:
        subprocess.run([bin_dir/'pg_ctl.exe','-D',data,'stop','-m','fast'],check=True)
    else:
        local_url()
