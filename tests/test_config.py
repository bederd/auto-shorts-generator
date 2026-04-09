import os
import yaml
from app.config import load_config

def test_config_loader(tmp_path):
    base_file = tmp_path / "base.yaml"
    local_file = tmp_path / "local.yaml"
    
    base_file.write_text(yaml.dump({"app": {"environment": "prod"}, "logging": {"level": "WARN"}}))
    local_file.write_text(yaml.dump({"logging": {"level": "DEBUG"}}))
    
    config = load_config(str(base_file), str(local_file))
    
    assert config.app.environment == "prod"
    assert config.logging.level == "DEBUG"
