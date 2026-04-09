import os
import yaml
from pydantic import BaseModel
from typing import Dict

class AgentProfile(BaseModel):
    agent_name: str
    base_skill_id: str
    description: str
    output_contract_name: str

class PromptRegistry:
    """Loads agent profiles from YAML definitions."""
    
    def __init__(self, profiles_dir: str = "agents/agent_profiles"):
        self.profiles: Dict[str, AgentProfile] = {}
        self._load_profiles(profiles_dir)
        
    def _load_profiles(self, profiles_dir: str):
        if not os.path.exists(profiles_dir):
            return
            
        for filename in os.listdir(profiles_dir):
            if filename.endswith(".yaml"):
                filepath = os.path.join(profiles_dir, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if data:
                        profile = AgentProfile(**data)
                        self.profiles[profile.agent_name] = profile
                        
    def get_profile(self, agent_name: str) -> AgentProfile:
        if agent_name not in self.profiles:
            raise KeyError(f"Agent profile '{agent_name}' not found in registry.")
        return self.profiles[agent_name]
