"""Loopback-only Rasa parser. No message store or access to the database."""
import os
os.environ.update(RASA_TELEMETRY_ENABLED="false",TF_CPP_MIN_LOG_LEVEL="3",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
import asyncio
import logging
import structlog
import json
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
from rasa.core.agent import Agent

if os.name == 'nt':
    # Rasa 3.6 adds an extended path prefix which rejects the mixed
    # separators used by Python 3.10 tarfile. Keep TarSafe validation.
    from rasa.engine.storage.local_model_storage import LocalModelStorage, TarSafe
    def extract_local_model(model_archive_path, temporary_directory):
        with TarSafe.open(model_archive_path, mode="r:gz") as archive:
            archive.extractall(temporary_directory)
        LocalModelStorage._assert_not_rasa2_archive(temporary_directory)
    LocalModelStorage._extract_archive_to_directory = staticmethod(extract_local_model)

model=Path(__file__).resolve().parent/'models/sitakel.tar.gz'
if os.getenv('SITAKEL_TEST_PORT') and os.getenv('SITAKEL_CANDIDATE') in ('v19','v20','v21','v22'):
    model=model.with_name('kandidat-'+os.environ['SITAKEL_CANDIDATE']+'.tar.gz')
loop=asyncio.new_event_loop()
asyncio.set_event_loop(loop)
agent=Agent.load(str(model))
# The standalone Agent otherwise prints user questions and entities to stdout.
structlog.configure(wrapper_class=structlog.make_filtering_bound_logger(logging.WARNING))
logging.disable(logging.INFO)

class Parser(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def do_POST(self):
        if self.path!='/parse' or self.headers.get('Origin') or self.headers.get_content_type()!='application/json':
            return self.send_error(403)
        try:
            length=int(self.headers['Content-Length'])
            if not 0<length<=8192:
                return self.send_error(400)
            value=json.loads(self.rfile.read(length))['text']
            parsed=loop.run_until_complete(agent.parse_message(value))
            data=json.dumps(dict(intent=parsed['intent'],entities=parsed['entities'])).encode()
        except Exception:
            return self.send_error(400)
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

if __name__ == '__main__':
    HTTPServer(('127.0.0.1',int(os.getenv('SITAKEL_TEST_PORT','5056'))),Parser).serve_forever()

