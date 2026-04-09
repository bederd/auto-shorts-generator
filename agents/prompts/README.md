# Prompt Orchestration Layer

This directory represents the dynamic prompt generation foundation for our pipeline agents. 
Rather than hardcoding giant AI prompt text, prompts are composed deterministically at runtime:

1) **Master Prompt**: Loaded via `SkillLoader` (integrates with Vibeship Spawner).
2) **Project Policy**: Strict operational bounds (e.g. no hallucination, schema enforcement).
3) **Task Instructions**: The runtime context and active assignment.
4) **Output Contracts**: Hard boundaries instructing exactly how the agent must format JSON results.

Agents generate structures, but core Python data models (Pydantic) dictate truth and validate output.
