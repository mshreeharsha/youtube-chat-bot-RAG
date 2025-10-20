from flask import Flask, request, jsonify
from chatapp import get_response, create_kb, initial_setup

app = Flask(__name__)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        reply = get_response(data['message'])
        return jsonify({'reply': reply})
    except Exception as e:
        return jsonify({"error": e}), 500

@app.route('/initialize', methods=['POST'])
def initialize():
    try:
        data = request.get_json()
        print(data)
        initial_setup()
        create_kb(data['video_id'])
        return jsonify({'status': "Successfully Initialized"})
    except Exception as e:
        return jsonify({"error": e}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
