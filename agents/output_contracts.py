"""
Strict definitions of output schemas expected from different agents.
"""

def get_router_contract() -> str:
    return "Output a JSON list containing trend IDs mapped to categories like 'tech', 'news', or 'entertainment'."

def get_research_contract() -> str:
    return "Output a JSON object with a 'facts' list of verified strings, and a 'sources' list of URLs."

def get_structuring_contract() -> str:
    return "Output a JSON object perfectly matching the ContentPacket schema."
