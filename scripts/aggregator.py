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

    def calculate_topic_sentiment(self):
        """按话题计算情绪"""
        if "topic" not in self.df.columns:
            return {}
        topic_stats = {}
        for topic in self.df["topic"].unique():
            topic_df = self.df[self.df["topic"] == topic]
            sentiment_counts = topic_df["sentiment"].value_counts()
            topic_stats[topic] = {
                label: {"count": int(sentiment_counts.get(label, 0))} for label in config.SENTIMENT_LABELS
            }
            topic_stats[topic]["total"] = len(topic_df)
        self.stats["topic_sentiment"] = topic_stats
        return topic_stats

    def calculate_source_distribution(self):
        """计算来源分布"""
        source_counts = self.df["source"].value_counts()
        self.stats["source_distribution"] = source_counts.head(10).to_dict()
        return self.stats["source_distribution"]

    def analyze_trend(self):
        """分析趋势"""
        distribution = self.stats.get("sentiment_distribution", self.calculate_sentiment_distribution())
        total = sum(d["count"] for d in distribution.values())
        if total == 0:
            return {"overall_sentiment": "neutral", "risk_level": "未知"}

        max_sentiment = max(distribution.items(), key=lambda x: x[1]["count"])[0]
        positive_ratio = distribution.get("positive", {}).get("percentage", 0)
        neutral_ratio = distribution.get("neutral", {}).get("percentage", 0)
        negative_ratio = distribution.get("negative", {}).get("percentage", 0)

        # 判断风险等级
        if negative_ratio > 30:
            risk_level = "高风险"
        elif negative_ratio > 15:
            risk_level = "中风险"
        else:
            risk_level = "低风险"

        # 生成趋势描述
        if positive_ratio > 60:
            trend_description = "市场情绪整体乐观积极，正面评价占主导"
        elif negative_ratio > 40:
            trend_description = "市场情绪谨慎偏悲观，负面评价较多，需关注潜在风险"
        elif positive_ratio > negative_ratio:
            trend_description = "市场情绪偏正面，但存在一定比例中性观点"
        elif negative_ratio > positive_ratio:
            trend_description = "市场情绪偏负面，正面信息相对不足"
        else:
            trend_description = "市场情绪以中性为主，信息面相对平稳"

        trend = {
            "overall_sentiment": max_sentiment,
            "confidence": round(distribution[max_sentiment]["percentage"] / 100, 3),
            "trend_description": trend_description,
            "positive_ratio": positive_ratio,
            "neutral_ratio": neutral_ratio,
            "negative_ratio": negative_ratio,
            "risk_level": risk_level
        }
        self.stats["trend"] = trend
        return trend

    def calculate_key_metrics(self):
        """计算关键指标"""
        key_metrics = {
            "total_news": len(self.df),
            "unique_sources": self.df["source"].nunique() if "source" in self.df.columns else 0,
        }
        self.stats["key_metrics"] = key_metrics
        return key_metrics

    def get_all_stats(self):
        """获取所有统计"""
        self.calculate_sentiment_distribution()
        self.calculate_topic_sentiment()
        self.calculate_source_distribution()
        self.analyze_trend()
        self.calculate_key_metrics()
        return self.stats


def main():
    import pandas as pd
    data = {
        "sentiment": ["positive"] * 15 + ["neutral"] * 25 + ["negative"] * 10,
        "topic": ["市场趋势"] * 20 + ["技术创新"] * 15 + ["其他"] * 15,
        "source": ["新浪财经"] * 30 + ["新浪证券"] * 20
    }
    df = pd.DataFrame(data)
    aggregator = DataAggregator()
    aggregator.load_data(df)
    stats = aggregator.get_all_stats()
    print(stats)

if __name__ == "__main__":
    main()