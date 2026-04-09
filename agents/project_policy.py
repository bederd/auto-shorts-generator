"""
Project-specific policy rules that override or constrain base agent behaviors.
"""

def get_core_policy() -> str:
    """Returns the strict foundational rules all agents must obey."""
    return """
PROJECT POLICIES:
1. NEVER hallucinate facts. If evidence is insufficient, fail explicitly.
2. NEVER output anything outside of the requested JSON schema.
3. Prompts only guide your reasoning; deterministic code validation is absolute.
4. Do not include introductory text or markdown wrappers in raw schema responses.
"""
