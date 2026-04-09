import os
from app.config import load_config
from core.utils.logger import setup_logging
from app.orchestrator import PipelineOrchestrator

def main():
    config = load_config()
    
    setup_logging(
        level=config.logging.level,
        log_dir=config.logging.logs_dir
    )
    
    os.makedirs(config.storage.data_dir, exist_ok=True)
    os.makedirs(config.storage.raw_dir, exist_ok=True)
    os.makedirs(config.storage.processed_dir, exist_ok=True)
    os.makedirs(config.storage.packets_dir, exist_ok=True)
    os.makedirs(config.storage.outputs_dir, exist_ok=True)
    
    orchestrator = PipelineOrchestrator(config)
    orchestrator.run()

if __name__ == "__main__":
    main()
