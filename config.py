"""
配置文件 - AI数据分析智能体
"""

# ==================== API配置 ====================
API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
USE_MOCK = True

# ==================== API配置 ====================
DASHSCOPE_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

# ==================== 数据配置 ====================
RAW_DATA_PATH = "data/raw_data.json"
PROCESSED_DATA_PATH = "processed/clean_data.csv"
OUTPUT_DIR = "output"

# ==================== 分析配置 ====================
API_INTERVAL = 0.5
MOCK_DELAY = 0.05
KEYWORD_COUNT = 5
SENTIMENT_LABELS = ["positive", "neutral", "negative"]

# ==================== 日志配置 ====================
LOG_LEVEL = "INFO"
