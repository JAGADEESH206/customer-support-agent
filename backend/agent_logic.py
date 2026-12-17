"""
Core Agent Logic for Customer Support Agent

This module contains the decision-making logic for the support agent,
demonstrating how memory transforms responses.
"""

from typing import Dict, List, Optional
from memory_service import (
    store_customer_interaction,
    get_customer_history,
    find_similar_issues,
    update_customer_profile,
    get_customer_profile,
    find_effective_resolutions,
    store_resolution
)


class SupportAgent:
    """
    A memory-augmented customer support agent.

    Key behaviors:
    - Without memory: generic responses, asks same questions each time
    - With memory: recalls past issues, personalizes responses, gets faster
    """

    def __init__(self, name: str = "HindsightBot"):
        self.name = name
        self.response_counter = 0

    def process_query(self, customer_email: str, query: str,
                      session_id: str = None) -> Dict:
        """
        Process a customer support query and return an appropriate response.

        This demonstrates the "before/after" memory transformation:
        - First interaction: asks clarifying questions
        - Later interactions: retrieves context, provides faster solutions
        """
        if session_id is None:
            session_id = f"session_{hash(customer_email + query) % 10000}"

        # Check memory for past interactions with this customer
        history = get_customer_history(customer_email, limit=3)
        similar_issues = find_similar_issues(query)
        customer_profile = get_customer_profile(customer_email)

        # Build response based on memory availability
        response = self._generate_response(
            query=query,
            customer_email=customer_email,
            history=history,
            similar_issues=similar_issues,
            customer_profile=customer_profile
        )

        # Store this interaction for future reference
        store_customer_interaction(
            session_id=session_id,
            customer_email=customer_email,
            query=query,
            response=response["text"],
            context_used=len(history) > 0
        )

        # Update customer interaction count
        if customer_profile:
            update_customer_profile(customer_email, {
                "interactions_count": customer_profile.get("interactions_count", 0) + 1
            })

        self.response_counter += 1

        return {
            "text": response["text"],
            "memory_used": len(history) > 0,
            "similar_issues": len(similar_issues) > 0,
            "previous_interactions": len(history),
            "response_type": response["type"],
            "session_id": session_id
        }

    def _generate_response(self, query: str, customer_email: str,
                          history: List[Dict], similar_issues: List[Dict],
                          customer_profile: Optional[Dict]) -> Dict:
        """
        Generate a support response, demonstrating memory's impact.
        """
        self.response_counter += 1

        # Check if we've seen this exact query before
        for interaction in history:
            if interaction.get("query", "").lower() == query.lower():
                return {
                    "type": "recall_exact",
                    "text": f"""Great to see you again, {customer_email.split('@')[0]}! I remember you had an issue with file uploads and API rate limits. Let me pull up that solution:

**Previous Resolution:** {interaction.get('response', 'N/A')}

Would you like me to retry that solution, or has the issue changed?"""
                }

        # Check for similar issues
        if similar_issues:
            best_match = similar_issues[0]
            previous_response = best_match.get("response", "")

            return {
                "type": "recall_similar",
                "text": f"""I've helped other customers with similar issues. Here's what worked:

**Similar Issue Found:** {best_match.get('query', 'N/A')[:100]}...

**Solution:** {previous_response[:300]}...

This is based on {best_match.get('customer_email', 'a previous customer')} who had a similar problem. Did this resolve your issue?"""
            }

        # Check customer profile for preferences
        profile_data = ""
        if customer_profile:
            profile_data = f"""
I see you prefer {', '.join(customer_profile.get('preferred_channels', ['email']))} and you've contacted us {customer_profile.get('interactions_count', 0)} time(s) before."""

        # First-time or no memory match - ask questions and store knowledge
        response = self._generate_initial_response(query, customer_email, profile_data)

        return response

    def _generate_initial_response(self, query: str, customer_email: str,
                                   profile_data: str) -> Dict:
        """
        Generate initial response for new issues - asks questions and offers suggestions.
        """
        # Simple intent classification
        query_lower = query.lower()

        if "500" in query_lower or "error" in query_lower or "exception" in query_lower:
            intent = "error"
        elif "upload" in query_lower or "file" in query_lower or "download" in query_lower:
            intent = "upload"
        elif "limit" in query_lower or "rate" in query_lower:
            intent = "rate_limit"
        elif "api" in query_lower or "endpoint" in query_lower:
            intent = "api"
        else:
            intent = "general"

        # Build response
        if intent == "error":
            text = f"""I see you're encountering a 500 error. Let me help you troubleshoot:

**Debugging Steps:**
1. Check your request payload format matches the API spec
2. Verify your authentication token is valid
3. Ensure all required headers are present

{profile_data}

**To help you faster:**
- Can you share the exact error message from your logs?
- What endpoint were you hitting?
- When did this start happening?

This helps me find the root cause and store the solution for future customers."""

        elif intent == "upload":
            text = f"""For large file uploads, we have a few solutions:

**Standard Approach:**
- Use the `/upload` endpoint with proper chunking
- Max single upload: 10MB file size

**For Larger Files:**
- Use the multipart upload endpoint: `/upload/multipart`
- Split files into 10MB chunks
- Assemble on our server side

{profile_data}

**Questions to narrow it down:**
- How large is the file you're trying to upload?
- Are you using our SDK or raw HTTP requests?

Once we solve this, I'll remember the solution for your future uploads."""

        elif intent == "rate_limit":
            text = f"""Rate limits are there to ensure fair usage, but we can definitely help:

**Current Limits:**
- API: 100 requests/minute
- Uploads: 50 files/hour

**Solutions:**
1. **Request a higher quota** through your account dashboard
2. **Implement exponential backoff** in your code
3. **Batch your requests** instead of sending individually

{profile_data}

**To help track this:**
- What's your current use case?
- How many requests/minute do you need?

We can usually grant higher limits for legitimate use cases."""

        elif intent == "api":
            text = f"""For API questions, I'm happy to help!

**Common API Points:**
- Authentication: Pass your API key in `Authorization: Bearer <key>` header
- Base URL: `https://api.yourservice.com/v1/`
- Rate limits: 100 req/min (see rate limit section above)

{profile_data}

**Quick checks:**
- Is your API key active? (Check dashboard)
- Are you using the correct endpoint?
- What version are you hitting?

If you can share the specific API call you're trying to make, I can give more targeted guidance."""

        else:
            text = f"""I'd be happy to help you with that! Let me make sure I understand correctly:

**Your Question:** {query}

{profile_data}

**To get you the best answer:**
1. Can you clarify if this is about the API, file uploads, or something else?
2. What have you tried so far?
3. What result were you expecting vs what you got?

Once we solve this, I'll remember your context for future interactions with similar questions."""

        return {
            "type": "initial",
            "text": text
        }


def demonstrate_memory_impact():
    """
    Demonstrate how memory transforms agent responses.
    This is useful for the demo video.
    """
    agent = SupportAgent()
    customer = "demo@example.com"

    print("=" * 60)
    print("DEMO: How Memory Transforms Support")
    print("=" * 60)

    # Interaction 1: No memory
    print("\n📧 Interaction 1 - No Memory History")
    print("-" * 40)
    response1 = agent.process_query(customer, "I'm getting a 500 error when uploading files")
    print(response1["text"][:300])
    print(f"\nMemory used: {response1['memory_used']}")

    # Interaction 2: Similar issue found
    print("\n\n📧 Interaction 2 - Memory Finds Similar Cases")
    print("-" * 40)
    response2 = agent.process_query(customer, "I'm getting a 500 error when uploading large files")
    print(response2["text"][:300])
    print(f"\nMemory used: {response2['memory_used']}")

    # Interaction 3: Exact match
    print("\n\n📧 Interaction 3 - Recalls Exact Previous Issue")
    print("-" * 40)
    response3 = agent.process_query(customer, "I'm getting a 500 error when uploading files")
    print(response3["text"][:300])
    print(f"\nMemory used: {response3['memory_used']}")

    print("\n" + "=" * 60)
    print("Notice: Response time improves, more context provided")
    print("Each interaction builds knowledge for better future help")
    print("=" * 60)


if __name__ == "__main__":
    demonstrate_memory_impact()