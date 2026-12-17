import yaml
from pathlib import Path


class Config:
    def __init__(self):
        config = self._load()
        self.data      = config["data"]
        self.training  = config["training"]
        self.inference = config["inference"]
        
    def _load(self, config: str = "config.yaml") -> dict:
        path = Path(config)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found at {path}")
        
        with open(path) as y:
            return yaml.safe_load(y)

    def predictions(self) -> Path:
        return Path(self.inference["path"])

    def inputs(self) -> Path:
        return Path(self.data["path"])