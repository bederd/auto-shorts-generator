from agents.project_policy import get_core_policy
from agents.skill_loader import SkillLoader
from agents.prompt_registry import PromptRegistry

class PromptBuilder:
    """Orchestrates base prompts, policies, and contracts into a final string."""
    
    def __init__(self, registry: PromptRegistry):
        self.registry = registry

    def build_agent_prompt(self, agent_name: str, task_instructions: str, contract_text: str) -> str:
        """Combines layers into one deterministic prompt."""
        profile = self.registry.get_profile(agent_name)
        base_prompt = SkillLoader.fetch_master_prompt(profile.base_skill_id)
        policy = get_core_policy()
        
        final_prompt = f"""{base_prompt}
        
{policy}
        
TASK INSTRUCTIONS:
{task_instructions}
        
OUTPUT CONTRACT:
{contract_text}
"""
        return final_prompt.strip()
