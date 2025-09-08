"""配置管理模块"""
import os
from typing import List, Dict, Any, Optional
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


class Config:
    """配置管理类"""
    
    def __init__(self, config_file: str = "config.yaml"):
        self.config_file = config_file
        self.config_data: Dict[str, Any] = {}
        self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        if yaml is None:
            self.config_data = {}
            return
            
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                loaded_data = yaml.safe_load(f)
                # 确保 config_data 始终是字典类型
                if isinstance(loaded_data, dict):
                    self.config_data = loaded_data
                else:
                    self.config_data = {}
    
    @property
    def glm_api_keys(self) -> List[str]:
        """获取GLM API keys"""
        # 优先使用环境变量
        env_keys = os.getenv("GLM_API_KEYS")
        if env_keys:
            return [key.strip() for key in env_keys.split(",")]
        
        # 使用配置文件
        return self.config_data.get("glm", {}).get("api_keys", [])
    
    @property
    def glm_model(self) -> str:
        """获取GLM模型名称"""
        return self.config_data.get("glm", {}).get("model", "glm-4.5")
    
    @property
    def max_concurrent(self) -> int:
        """获取最大并发数"""
        return self.config_data.get("concurrency", {}).get("max_concurrent", 3)
    
    @property
    def cache_dir(self) -> str:
        """获取缓存目录"""
        return self.config_data.get("cache", {}).get("directory", ".cache")
    
    @property
    def translation_config(self) -> Dict[str, Any]:
        """获取翻译配置"""
        return self.config_data.get("translation", {})
    
    def ensure_cache_dir(self):
        """确保缓存目录存在"""
        Path(self.cache_dir).mkdir(exist_ok=True)


# 全局配置实例
config = Config()