import ssl
import subprocess
import threading
import asyncio
import hashlib

from flask import Flask, request, make_response

from aioquic.asyncio import serve, QuicConnectionProtocol
from aioquic.quic.configuration import QuicConfiguration
from aioquic.quic.events import ProtocolNegotiated
from aioquic.h3.connection import H3Connection, H3_ALPN
from aioquic.h3.events import HeadersReceived, DataReceived


# generate a self-signed certificate for the server
subprocess.run([
    'openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
    '-days', '365', '-keyout', 'lab1ex4.key', '-out', 'lab1ex4.crt',
    '-subj', '/CN=server.netsec.lab',
    '-addext', 'subjectAltName=DNS:server.netsec.lab',
], check=True)

# tls context for the tcp server
tlsc = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
tlsc.load_cert_chain('lab1ex4.crt', 'lab1ex4.key')

# app for TLS over TCP
app1 = Flask(__name__)
app1.secret_key = 'k'

# advertise http/3 on udp 4433 to the client
@app1.route('/')
def idx():
    resp = make_response('', 200)
    resp.headers['Alt-Svc'] = 'h3=":4433"'
    return resp

# report the protocol used by the request
@app1.route('/proto')
def proto():
    return request.environ.get('SERVER_PROTOCOL', 'HTTP/1.1'), 200

# sha-256 of the request body
@app1.route('/hash', methods=['POST'])
def hash_tcp():
    body = request.get_data()
    return hashlib.sha256(body).hexdigest(), 200


# run flask over tls on tcp 4433
def run_tcp():
    app1.run(
        host='0.0.0.0',
        port=4433,
        ssl_context=tlsc,
        threaded=True,
        use_reloader=False
    )

# minimal http/3 server over quic: the class was generated with AI, except
# for the handle_request method, which was written by me
class H3ServerProtocol(QuicConnectionProtocol):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.http = None
        self.requests = {}

    def quic_event_received(self, event):

        if isinstance(event, ProtocolNegotiated):
            self.http = H3Connection(self._quic)
            return

        if self.http is None:
            return

        for http_event in self.http.handle_event(event):

            if isinstance(http_event, HeadersReceived):

                headers = dict(http_event.headers)

                method = headers.get(b':method', b'').decode()
                path = headers.get(b':path', b'').decode()
                stream_id = http_event.stream_id

                self.requests[stream_id] = {
                    'method': method,
                    'path': path,
                    'body': bytearray()
                }

                if http_event.stream_ended:
                    self.handle_request(stream_id)

            elif isinstance(http_event, DataReceived):

                stream_id = http_event.stream_id

                if stream_id in self.requests:
                    self.requests[stream_id]['body'].extend(
                        http_event.data
                    )

                    if http_event.stream_ended:
                        self.handle_request(stream_id)

    
# method to handle the request and send a response
    def handle_request(self, stream_id):

        requests = self.requests.pop(stream_id)

        if requests['method'] == 'GET' and requests['path'] == '/':
            status = 200
            response = b'OK'

        elif requests['method'] == 'GET' and requests['path'] == '/proto':
            status = 200
            response = b'HTTP/3'

        elif requests['method'] == 'POST' and requests['path'] == '/hash':
            status = 200
            response = hashlib.sha256(bytes(requests['body'])).hexdigest().encode()


        self.http.send_headers(
            stream_id=stream_id,
            headers=[
                (b':status', str(status).encode()),
                (b'content-type', b'text/plain'),
                (b'content-length', str(len(response)).encode())
            ]
        )

        self.http.send_data(
            stream_id=stream_id,
            data=response,
            end_stream=True
        )

        self.transmit()


# quic/http3 server configuration
quic_config = QuicConfiguration(
    is_client=False,
    alpn_protocols=H3_ALPN
)

# reuse the same certificate for quic
quic_config.load_cert_chain(
    'lab1ex4.crt',
    'lab1ex4.key'
)

# run the http/3 server in the main thread
async def run_http3():
    await serve(
        host='0.0.0.0',
        port=4433,
        configuration=quic_config,
        create_protocol=H3ServerProtocol
    )

    await asyncio.Future()



# run the tcp server in a background thread
tcp_thread = threading.Thread(
    target=run_tcp,
    daemon=True
)

tcp_thread.start()

print('Both servers are running')


# start the http/3 server
asyncio.run(run_http3())
