"""
app.py - Simple Flask Web UI for the Custom ReAct Engine
Connects the browser UI (templates/index.html) to ReActAgent (agent.py).
"""

from flask import Flask, render_template, request, jsonify
from agent import ReActAgent

app = Flask(__name__)


@app.route("/")
def index():
    """Serve the main UI page."""
    return render_template("index.html")


@app.route("/api/run", methods=["POST"])
def run_agent():
    """Run the ReAct agent on the user's query and return JSON."""
    payload = request.get_json(silent=True) or {}
    query = str(payload.get("query", "")).strip()
    simulate_error = bool(payload.get("simulate_error", False))

    if not query:
        return jsonify({
            "success": False,
            "error": "Please enter a question first."
        }), 400

    agent = ReActAgent(max_iterations=3, verbose=False)
    result = agent.run(query, simulate_initial_error=simulate_error)
    return jsonify(result)


if __name__ == "__main__":
    print("Starting Custom ReAct Engine UI at http://127.0.0.1:5000")
    app.run(debug=True, host="127.0.0.1", port=5000)
