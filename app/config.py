import os
import yaml
from pydantic import BaseModel, Field

class AppConfig(BaseModel):
    environment: str = "development"
    language: str = "en"
    country: str = "US"

class LoggingConfig(BaseModel):
    level: str = "INFO"
    logs_dir: str = "./data/logs"

class StorageConfig(BaseModel):
    data_dir: str = "./data"
    raw_dir: str = "./data/raw"
    processed_dir: str = "./data/processed"
    packets_dir: str = "./data/packets"
    outputs_dir: str = "./data/outputs"

class SeleniumConfig(BaseModel):
    enabled: bool = False
    headless: bool = True
    download_dir: str = "./data/raw/downloads"
    strategy: str = "export_csv"
    trends_url: str = "https://trends.google.com/trending?geo=TR&hl=tr"
    window_width: int = 1440
    window_height: int = 2200
    download_timeout_sec: int = 30

class PipelineConfig(BaseModel):
    trend_provider: str = "selenium"
    dry_run: bool = True
    max_selected_trends: int = 5
    enable_prompt_agents: bool = False

class MasterConfig(BaseModel):
    app: AppConfig = Field(default_factory=AppConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    selenium: SeleniumConfig = Field(default_factory=SeleniumConfig)
    pipeline: PipelineConfig = Field(default_factory=PipelineConfig)

def load_config(base_path: str = "configs/base.yaml", local_path: str = "configs/local.yaml") -> MasterConfig:
    config_dict = {}
    
    if os.path.exists(base_path):
        with open(base_path, "r", encoding="utf-8") as f:
            base_data = yaml.safe_load(f) or {}
            config_dict.update(base_data)
            
    if os.path.exists(local_path):
        with open(local_path, "r", encoding="utf-8") as f:
            local_data = yaml.safe_load(f) or {}
            for k, v in local_data.items():
                if isinstance(v, dict) and k in config_dict:
                    config_dict[k].update(v)
                else:
                    config_dict[k] = v
                    
    return MasterConfig(**config_dict)
