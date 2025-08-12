from flask import Flask, request, render_template_string, jsonify

app = Flask(__name__)
messages = []

@app.route("/")
def home():
    return render_template_string("""
        <form method="post" action="/send">
            <input name="msg" placeholder="Type a message">
            <button>Send</button>
        </form>
        <a href="/api/messages">View JSON</a>
    """)

@app.route("/send", methods=["POST"])
def send():
    messages.append(request.form["msg"])
    return "Message stored! <a href='/'>Go back</a>"

@app.route("/api/messages")
def api_messages():
    return jsonify(messages)

if __name__ == "__main__":
    app.run(debug=True)
