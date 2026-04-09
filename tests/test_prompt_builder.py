from agents.prompt_builder import PromptBuilder
from agents.prompt_registry import PromptRegistry

class MockRegistry(PromptRegistry):
    def __init__(self):
        from agents.prompt_registry import AgentProfile
        self.profiles = {
            "test_agent": AgentProfile(
                agent_name="test_agent", 
                base_skill_id="test_skill", 
                description="test", 
                output_contract_name="test_contract"
            )
        }

def test_prompt_builder_composition():
    registry = MockRegistry()
    builder = PromptBuilder(registry)
    
    prompt = builder.build_agent_prompt("test_agent", "Do task X.", "Return JSON.")
    
    assert "MASTER PROMPT TEMPLATE" in prompt
    assert "PROJECT POLICIES:" in prompt
    assert "TASK INSTRUCTIONS:" in prompt
    assert "Do task X." in prompt
    assert "Return JSON." in prompt
