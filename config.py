"""
配置文件 - 新浪新闻舆情分析Agent
"""

# ==================== API配置 ====================
API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
USE_MOCK = True

# ==================== 新浪新闻配置 ====================
SINA_NEWS_URL = "https://search.sina.com.cn/"
SINA_PARAMS = {
    "q": "",          # 搜索关键词
    "range": "all",   # 搜索范围
    "c": "news",      # 新闻
    "from": "index",
    "ie": "utf-8"
}
MAX_NEWS_COUNT = 50   # 最大抓取条数
REQUEST_TIMEOUT = 15   # 请求超时(秒)

# ==================== 分析配置 ====================
DASHSCOPE_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
API_INTERVAL = 0.5
MOCK_DELAY = 0.02
KEYWORD_COUNT = 5
TOPIC_COUNT = 5
SENTIMENT_LABELS = ["positive", "neutral", "negative"]

# ==================== 路径配置 ====================
RAW_DATA_PATH = "data/raw_data.json"
PROCESSED_DATA_PATH = "processed/clean_data.csv"
OUTPUT_DIR = "output"