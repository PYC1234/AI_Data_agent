"""
聚合分析模块 - 多条数据聚合统计分析
"""

import pandas as pd
from collections import Counter
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config


class DataAggregator:
    """数据聚合器"""

    def __init__(self):
        self.df = None
        self.stats = {}

    def load_data(self, df):
        """加载数据"""
        self.df = df
        return self

    def calculate_sentiment_distribution(self):
        """计算情绪分布"""
        sentiment_counts = self.df["sentiment"].value_counts()
        total = len(self.df)
        distribution = {}
        for label in config.SENTIMENT_LABELS:
            count = sentiment_counts.get(label, 0)
            distribution[label] = {"count": int(count), "percentage": round(count / total * 100, 2) if total > 0 else 0}
        self.stats["sentiment_distribution"] = distribution
        return distribution

    def calculate_category_sentiment(self):
        """按类别计算情绪"""
        category_stats = {}
        for category in self.df["category"].unique():
            category_df = self.df[self.df["category"] == category]
            sentiment_counts = category_df["sentiment"].value_counts()
            category_stats[category] = {
                label: {"count": int(sentiment_counts.get(label, 0)), "percentage": round(sentiment_counts.get(label, 0) / len(category_df) * 100, 2)} for label in config.SENTIMENT_LABELS
            }
            category_stats[category]["total"] = len(category_df)
        self.stats["category_sentiment"] = category_stats
        return category_stats

    def extract_top_keywords(self, top_n=10):
        """提取高频关键词"""
        all_keywords = []
        for keywords in self.df["keywords"]:
            if isinstance(keywords, list):
                all_keywords.extend(keywords)
        keyword_counter = Counter(all_keywords)
        top_keywords = keyword_counter.most_common(top_n)
        self.stats["top_keywords"] = [{"keyword": kw, "count": count} for kw, count in top_keywords]
        return self.stats["top_keywords"]

    def calculate_keyword_by_sentiment(self):
        """按情绪统计关键词"""
        keyword_by_sentiment = {}
        for sentiment in config.SENTIMENT_LABELS:
            sentiment_df = self.df[self.df["sentiment"] == sentiment]
            all_keywords = [kw for kws in sentiment_df["keywords"] if isinstance(kws, list) for kw in kws]
            keyword_by_sentiment[sentiment] = dict(Counter(all_keywords).most_common(10))
        self.stats["keyword_by_sentiment"] = keyword_by_sentiment
        return keyword_by_sentiment

    def analyze_trend(self):
        """分析趋势"""
        distribution = self.stats.get("sentiment_distribution", self.calculate_sentiment_distribution())
        max_sentiment = max(distribution.items(), key=lambda x: x[1]["count"])[0]
        confidence = distribution[max_sentiment]["percentage"] / 100
        trend_description = self._generate_trend_description(distribution, max_sentiment)
        trend = {
            "overall_sentiment": max_sentiment,
            "confidence": round(confidence, 3),
            "trend_description": trend_description,
            "positive_ratio": distribution["positive"]["percentage"],
            "neutral_ratio": distribution["neutral"]["percentage"],
            "negative_ratio": distribution["negative"]["percentage"]
        }
        self.stats["trend"] = trend
        return trend

    def _generate_trend_description(self, distribution, dominant):
        """生成趋势描述"""
        positive_pct = distribution["positive"]["percentage"]
        negative_pct = distribution["negative"]["percentage"]
        if positive_pct > 60:
            return "市场情绪整体乐观积极，正面评价占主导"
        elif negative_pct > 40:
            return "市场情绪谨慎偏悲观，负面评价较多，需关注潜在风险"
        elif positive_pct > negative_pct:
            return "市场情绪偏正面，但存在一定比例中性观点"
        elif negative_pct > positive_pct:
            return "市场情绪偏负面，正面信息相对不足"
        return "市场情绪以中性为主，信息面相对平稳"

    def get_all_stats(self):
        """获取所有统计"""
        self.calculate_sentiment_distribution()
        self.calculate_category_sentiment()
        self.extract_top_keywords()
        self.calculate_keyword_by_sentiment()
        self.analyze_trend()
        return self.stats


def main():
    data = {
        "sentiment": ["positive"] * 15 + ["neutral"] * 25 + ["negative"] * 10,
        "keywords": [["产品", "质量", "服务"]] * 50,
        "category": ["电商"] * 30 + ["金融"] * 20
    }
    df = pd.DataFrame(data)
    aggregator = DataAggregator()
    aggregator.load_data(df)
    print(aggregator.generate_summary_report())

if __name__ == "__main__":
    main()
