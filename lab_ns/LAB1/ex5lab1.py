from flask import Flask, request

# app for the hidden service
app = Flask(__name__)
# last value sent to /claim
last_token = ""   

@app.route("/")
def idx():
    return "", 200

# store the token
@app.route("/claim", methods=["POST"])
def claim():
    global last_token
    last_token = request.data.decode()
    return "", 200

# return the stored token
@app.route("/claim", methods=["GET"])
def get_claim():
    global last_token
    return last_token, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8090)

# generated onion address
# r5cwkshqtarp2xhu3njgmqr3b3czflhpnsb2exzzbum3qamiwapvi5id.onion

