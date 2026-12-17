"""
Hindsight Memory Service for Customer Support Agent

This module handles all memory operations using Hindsight:
- Storing support tickets and resolutions
- Recalling past interactions
- Building customer profiles over time
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Optional

# Simulated Hindsight client (in production, use actual Hindsight SDK)
class HindsightClient:
    """Mock Hindsight client for demonstration"""

    def __init__(self, api_key: str = None, endpoint: str = "http://localhost:8080"):
        self.api_key = api_key or os.getenv("HINDSIGHT_API_KEY", "demo-key")
        self.endpoint = endpoint
        self.store = {}  # In-memory store for demo

    def retain(self, collection: str, document: Dict) -> str:
        """Store a document in memory (simulates Hindsight retain)"""
        doc_id = f"{collection}_{len(self.store.get(collection, []))}"
        if collection not in self.store:
            self.store[collection] = []

        self.store[collection].append({
            "id": doc_id,
            **document,
            "created_at": datetime.now().isoformat()
        })
        return doc_id

    def recall(self, collection: str, query: str, limit: int = 5) -> List[Dict]:
        """Recall relevant documents (simulates Hindsight recall)"""
        results = []
        if collection in self.store:
            # Simple keyword search for demo
            for doc in self.store[collection]:
                score = 0
                doc_str = json.dumps(doc).lower()
                for word in query.lower().split():
                    if word in doc_str:
                        score += 1
                if score > 0:
                    results.append({"_score": score, **doc})

        # Sort by score and return
        results.sort(key=lambda x: x["_score"], reverse=True)
        return results[:limit]

    def query(self, collection: str, query: Dict) -> List[Dict]:
        """Advanced query using Hindsight query syntax"""
        # This would use Hindsight's query language in production
        return self.recall(collection, query.get("query", ""), query.get("limit", 5))


# Global memory client instance
_memory_client = None

def get_memory_client() -> HindsightClient:
    """Singleton pattern to get memory client"""
    global _memory_client
    if _memory_client is None:
        _memory_client = HindsightClient()
    return _memory_client


# Collection names
TICKETS_COLLECTION = "support_tickets"
CUSTOMERS_COLLECTION = "customers"
RESOLUTIONS_COLLECTION = "resolutions"


def store_customer_interaction(session_id: str, customer_email: str,
                                  query: str, response: str,
                                  context_used: bool = False) -> str:
    """
    Store a customer support interaction in memory.

    Args:
        session_id: Unique session identifier
        customer_email: Customer email for identification
        query: Customer's question/issue
        response: Agent's response
        context_used: Whether memory was used in response

    Returns:
        Document ID of stored interaction
    """
    client = get_memory_client()

    document = {
        "session_id": session_id,
        "customer_email": customer_email,
        "query": query,
        "response": response,
        "context_used": context_used,
        "timestamp": datetime.now().isoformat()
    }

    return client.retain(TICKETS_COLLECTION, document)


def get_customer_history(customer_email: str, limit: int = 10) -> List[Dict]:
    """
    Recall past interactions with a customer.

    Args:
        customer_email: Customer identifier
        limit: Maximum number of past interactions to return

    Returns:
        List of past customer interactions
    """
    client = get_memory_client()

    results = client.recall(TICKETS_COLLECTION, customer_email, limit)
    return results


def find_similar_issues(query: str, limit: int = 5) -> List[Dict]:
    """
    Find past tickets that might help resolve current issue.

    Args:
        query: The current customer issue
        limit: Maximum similar issues to return

    Returns:
        List of similar past tickets
    """
    client = get_memory_client()

    results = client.recall(TICKETS_COLLECTION, query, limit)
    return results


def update_customer_profile(customer_email: str, profile_update: Dict) -> str:
    """
    Update or create a customer profile in memory.

    Args:
        customer_email: Customer identifier
        profile_update: Profile data to store/update

    Returns:
        Document ID
    """
    client = get_memory_client()

    profile = {
        "customer_email": customer_email,
        "interactions_count": profile_update.get("interactions_count", 0),
        "preferred_channels": profile_update.get("preferred_channels", ["email"]),
        "common_issues": profile_update.get("common_issues", []),
        "last_updated": datetime.now().isoformat()
    }

    return client.retain(CUSTOMERS_COLLECTION, profile)


def get_customer_profile(customer_email: str) -> Optional[Dict]:
    """
    Retrieve a customer's profile from memory.

    Args:
        customer_email: Customer identifier

    Returns:
        Customer profile or None
    """
    client = get_memory_client()
    results = client.recall(CUSTOMERS_COLLECTION, customer_email, 1)
    return results[0] if results else None


def store_resolution(issue_type: str, solution: str, worked: bool = True) -> str:
    """
    Store a resolution pattern that worked (or didn't work).

    Args:
        issue_type: Type of issue (e.g., "login_failed", "api_error_500")
        solution: The solution that was applied
        worked: Whether the solution was successful

    Returns:
        Document ID
    """
    client = get_memory_client()

    document = {
        "issue_type": issue_type,
        "solution": solution,
        "worked": worked,
        "success_rate": 1.0 if worked else 0.0,
        "timestamp": datetime.now().isoformat()
    }

    return client.retain(RESOLUTIONS_COLLECTION, document)


def find_effective_resolutions(issue_type: str) -> List[Dict]:
    """
    Find solutions that have worked for similar issues.

    Args:
        issue_type: Type of issue to search for

    Returns:
        List of effective resolutions
    """
    client = get_memory_client()
    results = client.recall(RESOLUTIONS_COLLECTION, issue_type, 10)
    return [r for r in results if r.get("worked", False)]


# Demo: Pre-populate with sample data
def seed_sample_data():
    """Seed memory with sample customer interactions for demo"""
    client = get_memory_client()

    # Sample customer
    store_customer_profile("acme-corp@example.com", {
        "interactions_count": 0,
        "preferred_channels": ["email", "slack"],
        "common_issues": []
    })

    # Sample tickets
    store_customer_interaction(
        session_id="demo_001",
        customer_email="acme-corp@example.com",
        query="I'm getting a 500 error when I try to upload files larger than 10MB",
        response="For files larger than 10MB, please use the multipart upload endpoint. Here's the curl command to try...",
        context_used=False
    )

    store_customer_interaction(
        session_id="demo_002",
        customer_email="acme-corp@example.com",
        query="API rate limit exceeded - what's the limit?",
        response="Our current limit is 100 requests per minute. For higher volumes, you can request a quota increase through your account dashboard.",
        context_used=False
    )

    # Sample resolutions
    store_resolution("file_too_large", "Using multipart upload with 10MB chunks resolved the issue for most users", True)
    store_resolution("rate_limit", "Increasing quota through account dashboard resolves rate limiting concerns", True)

    print("Sample data seeded successfully!")


if __name__ == "__main__":
    seed_sample_data()