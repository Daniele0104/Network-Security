import ssl, subprocess, threading
from flask import Flask, jsonify, request, session

# generate a self-signed certificate for the server
subprocess.run([
    'openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes',
    '-days', '365', '-keyout', 'lab1ex3.key', '-out', 'lab1ex3.crt',
    '-subj', '/CN=server.netsec.lab',
    '-addext', 'subjectAltName=DNS:server.netsec.lab',
], check=True)

# tls context for the tcp server

tlsc = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
tlsc.load_cert_chain('lab1ex3.crt', 'lab1ex3.key')

mtls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
mtls.load_cert_chain('lab1ex3.crt', 'lab1ex3.key')
# verify the client certificate against the ca.crt certificate
mtls.verify_mode = ssl.CERT_REQUIRED       
mtls.load_verify_locations('ca.crt')

# session-based login over TLS
app1 = Flask(__name__)
app1.secret_key = 'k'
# setting the session cookie as required
app1.config.update(SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True)

@app1.route('/')
def idx(): return '', 200

# login with the fixed password and store the user in the session
@app1.route('/login', methods=['POST'])
def login():
    payload = request.get_json() or {}
    if payload.get('password') == 'netsec':
        session['user'] = payload['user']
        return 'ok'
    return '', 401

# return the user stored in the session, if any
@app1.route('/me')
def me():
    usr = session.get('user')
    if not usr:
        return '', 401
    return jsonify(user=usr)

# app for mTLS
app2 = Flask(__name__)

# read the client certificate and return its common name
@app2.route('/whoami')
def whoami():
    peer_cert = request.environ['werkzeug.socket'].getpeercert()
    for field in peer_cert.get('subject', ()):
        for name, value in field:
            if name == 'commonName':
                return value
    return '?', 400


# run app2 in the background while app1 runs in the main thread
threading.Thread(
    target=lambda: app2.run(host='0.0.0.0', port=8444, ssl_context=mtls),
    daemon=True,
).start()
app1.run(host='0.0.0.0', port=8443, ssl_context=tlsc)
