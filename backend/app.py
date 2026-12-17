"""
Backend API Server for Memory-Augmented Customer Support Agent

This Flask server provides the API endpoints for the frontend to interact with.
It demonstrates how Hindsight memory is integrated into every request.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from agent_logic import SupportAgent
from memory_service import (
    store_resolution,
    find_effective_resolutions,
    seed_sample_data
)
import os

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from frontend

# Initialize the support agent
agent = SupportAgent()


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Handle incoming chat messages from the frontend.

    Request body:
    {
        "customer_email": "user@example.com",
        "query": "I'm having trouble with...",
        "session_id": "optional-session-id"
    }

    Response:
    {
        "text": "Response text...",
        "memory_used": true/false,
        "similar_issues": true/false,
        "previous_interactions": 0,
        "response_type": "initial/recall_similar/recall_exact",
        "session_id": "session-id"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        customer_email = data.get('customer_email', 'anonymous@customer.com')
        query = data.get('query', '')
        session_id = data.get('session_id')

        if not query:
            return jsonify({"error": "Query is required"}), 400

        # Process the query through the memory-augmented agent
        response = agent.process_query(
            customer_email=customer_email,
            query=query,
            session_id=session_id
        )

        return jsonify(response)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/resolutions', methods=['GET'])
def get_resolutions():
    """
    Get all stored resolutions for demo purposes.
    Shows how memory builds a knowledge base over time.
    """
    try:
        resolutions = find_effective_resolutions("file_too_large")
        if not resolutions:
            resolutions = find_effective_resolutions("rate_limit")
        if not resolutions:
            resolutions = find_effective_resolutions("")

        return jsonify({"resolutions": resolutions})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/history/<email>', methods=['GET'])
def get_history(email):
    """
    Get a customer's interaction history from memory.
    Demonstrates recall capabilities.
    """
    try:
        from memory_service import get_customer_history
        history = get_customer_history(email, limit=10)
        return jsonify({"history": history})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """
    Get demo statistics showing memory's impact.
    """
    try:
        stats = {
            "memory_enabled": True,
            "agent_name": agent.name,
            "total_interactions": agent.response_counter,
            "features": [
                "Customer history recall",
                "Similar issue matching",
                "Resolution pattern learning",
                "Profile building"
            ]
        }
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/', methods=['GET'])
def index():
    """Root endpoint - basic info"""
    return jsonify({
        "name": "Hindsight Customer Support Agent",
        "version": "1.0.0",
        "endpoints": [
            "/api/chat - POST a customer query",
            "/api/history/<email> - GET customer history",
            "/api/resolutions - GET stored resolutions",
            "/api/stats - GET agent statistics"
        ]
    })


if __name__ == '__main__':
    print("=" * 60)
    print("Starting Memory-Augmented Support Agent Server")
    print("=" * 60)

    # Seed sample data for demo
    print("\nSeeding sample memory data...")
    seed_sample_data()

    # Start Flask server
    port = int(os.environ.get('PORT', 5000))
    print(f"\nServer running on http://localhost:{port}\n")

    # Run the app with debug=True for development
    app.run(host='0.0.0.0', port=port, debug=True)