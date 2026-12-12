from flask import Flask, jsonify, request

app = Flask(__name__)

# dictionary to store the notes
dictionary = {}     
# next id to assign
cont_id = 0    


@app.route("/", methods=["GET"])
def idx():
  return jsonify({"message": "OK"}), 200

# echo back the "msg" query parameter
@app.route("/echo", methods=["GET"])
def get_echo():
  msg = request.args.get("msg")
  if not msg:
    return jsonify({"error": "Missing 'msg' parameter"}), 400
  return jsonify({"msg": msg}), 200

# fetch a single note by id
@app.route("/notes/<int:note_id>", methods=["GET"])
def getbyID(note_id):
  if note_id not in dictionary:
    return jsonify({"error": "Note not found"}), 404
  return jsonify(dictionary[note_id]), 200

# delete a note by id
@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete(note_id):
  if note_id not in dictionary:
    return jsonify({"error": "Note not found"}), 404
  del dictionary[note_id]
  return "", 204


@app.route("/notes", methods=["POST"])
def post():
  global cont_id

  # check if the request has a valid JSON body with a "text" field
  body = request.get_json()
  if not isinstance(body, dict) or "text" not in body:
    return jsonify({"error": "Malformed JSON or missing 'text' field"}), 400
  
  text = body.get("text")
  if text is None or not isinstance(text, str) or text.strip() == "":
    return jsonify({"error": "Missing or malformed text"}), 400

  # assign a new id and store the note
  current_id = cont_id
  dictionary[current_id] = {"id": current_id, "text": text}
  cont_id += 1

  return jsonify({"id": current_id}), 201


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=8080, debug=True)
