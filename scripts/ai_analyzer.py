"""
AI分析模块 - 基于通义千问API的智能分析
"""

import json
import time
import random
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import API_KEY, USE_MOCK, DASHSCOPE_URL, API_INTERVAL, MOCK_DELAY, KEYWORD_COUNT


class AIAnalyzer:
    """AI分析器 - 情绪分析、关键词提取、文本总结"""

    def __init__(self, api_key=None, use_mock=None):
        self.api_key = api_key or API_KEY
        self.use_mock = use_mock if use_mock is not None else USE_MOCK
        self.session = requests.Session()

    def analyze_text(self, text):
        """分析单条文本"""
        if not text or not text.strip():
            return self._get_empty_result()

        if self.use_mock:
            return self._mock_analyze(text)

        try:
            return self._call_api(text)
        except Exception as e:
            print(f"[AI Analyzer] API调用失败，降级到Mock: {str(e)}")
            return self._mock_analyze(text)

    def _mock_analyze(self, text):
        """Mock分析"""
        time.sleep(MOCK_DELAY)

        # 舆情情绪关键词
        positive_keywords = ["好", "棒", "赞", "喜欢", "爱了", "绝了", "太棒", "牛", "强", "顶", "暖", "甜", "爽", "感动", "泪目", "笑死", "吹爆", "安利", "种草", "推荐"]
        negative_keywords = ["差", "烂", "失望", "坑", "骗", "无语", "离谱", "服了", "塌房", "恶心", "难看", "难吃", "贵", "黑", "骂", "喷", "滚", "丑", "假"]
        neutral_keywords = ["客观", "评价", "一般", "普通", "正常", "就是", "感觉", "据说", "听说", "可能"]

        positive_count = sum(1 for kw in positive_keywords if kw in text)
        negative_count = sum(1 for kw in negative_keywords if kw in text)
        neutral_count = sum(1 for kw in neutral_keywords if kw in text)

        keywords = self._extract_mock_keywords(text)

        if positive_count > negative_count and positive_count > neutral_count:
            sentiment = "positive"
        elif negative_count > positive_count and negative_count > neutral_count:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        summary = self._generate_mock_summary(text, sentiment)

        return {"sentiment": sentiment, "keywords": keywords, "summary": summary}

    def _extract_mock_keywords(self, text):
        """提取Mock关键词"""
        keyword_pool = [
            "热门话题", "网友热议", "刷屏", "爆料", "反转",
            "市场", "行业", "企业", "公司", "投资",
            "政策", "监管", "技术", "创新", "增长",
            "业绩", "股价", "利润", "营收", "发展",
            "风险", "挑战", "机遇", "机会", "前景"
        ]
        relevant_keywords = []
        for kw in keyword_pool:
            if any(char in text for char in kw[:2]):
                relevant_keywords.append(kw)
        if len(relevant_keywords) < KEYWORD_COUNT:
            remaining = [k for k in keyword_pool if k not in relevant_keywords]
            relevant_keywords.extend(random.sample(remaining, min(KEYWORD_COUNT - len(relevant_keywords), len(remaining))))
        return relevant_keywords[:KEYWORD_COUNT]

    def _generate_mock_summary(self, text, sentiment):
        """生成Mock总结"""
        sentiment_text = {"positive": "整体评价正面", "neutral": "整体评价中性", "negative": "整体评价偏负面"}
        short_text = text[:20] if len(text) > 20 else text
        return f"{sentiment_text[sentiment]}，相关内容：{short_text}..."

    def _call_api(self, text):
        """调用通义千问API"""
        prompt = self._build_prompt(text)
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"}
        payload = {"model": "qwen-turbo", "input": {"prompt": prompt}, "parameters": {"temperature": 0.7, "max_tokens": 500}}

        response = self.session.post(DASHSCOPE_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        return self._parse_api_response(result)

    def _build_prompt(self, text):
        """构建Prompt"""
        return f"""你是一个专业的数据分析师，请对以下文本进行分析：
1. 判断情绪（正面/中性/负面）
2. 提取3-5个关键词
3. 用一句话总结

请返回JSON格式：
{{"sentiment": "positive/neutral/negative", "keywords": ["关键词1", "关键词2", "关键词3"], "summary": "一句话总结"}}

待分析文本：{text}"""

    def _parse_api_response(self, response):
        """解析API响应"""
        try:
            output_text = response.get("output", {}).get("text", "")
            if isinstance(output_text, str):
                result = json.loads(output_text)
            else:
                result = output_text
            return {
                "sentiment": result.get("sentiment", "neutral"),
                "keywords": result.get("keywords", [])[:KEYWORD_COUNT],
                "summary": result.get("summary", "")
            }
        except (json.JSONDecodeError, KeyError):
            return {"sentiment": "neutral", "keywords": ["数据分析", "市场研究", "行业洞察"], "summary": "文本分析完成"}

    def analyze_batch(self, df, text_column="text_for_analysis", progress_callback=None):
        """批量分析"""
        results = []
        total = len(df)
        print(f"[AI Analyzer] 开始批量分析 {total} 条数据... (模式: {'Mock' if self.use_mock else 'API'})")

        for idx, row in df.iterrows():
            result = self.analyze_text(row[text_column])
            results.append(result)
            if progress_callback and (idx + 1) % 10 == 0:
                print(f"[进度] AI分析中... {idx + 1}/{total}")
            if not self.use_mock:
                time.sleep(API_INTERVAL)

        df = df.copy()
        df["sentiment"] = [r["sentiment"] for r in results]
        df["ai_keywords"] = [r["keywords"] for r in results]
        df["summary"] = [r["summary"] for r in results]
        print(f"[AI Analyzer] 批量分析完成，共处理 {total} 条数据")
        return df

    def _get_empty_result(self):
        return {"sentiment": "neutral", "keywords": [], "summary": ""}


def main():
    analyzer = AIAnalyzer(use_mock=True)
    test_texts = [
        "茅台股价再创新高，价值投资首选",
        "产品质量太差，失望透顶",
        "客观来说表现一般"
    ]
    for text in test_texts:
        print(f"文本: {text}")
        print(f"结果: {analyzer.analyze_text(text)}\n")

if __name__ == "__main__":
    main()