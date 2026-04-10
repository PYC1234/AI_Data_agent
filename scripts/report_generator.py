"""
报告生成模块 - 生成专业分析报告
"""

import json
import os
from datetime import datetime
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OUTPUT_DIR


class ReportGenerator:
    """报告生成器"""

    def __init__(self, output_dir=None):
        self.output_dir = output_dir or OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
        self.stats = {}
        self.topic = ""

    def set_stats(self, stats):
        """设置统计数据"""
        self.stats = stats
        return self

    def set_topic(self, topic):
        """设置分析主题"""
        self.topic = topic
        return self

    def generate_json_report(self, filename="report.json"):
        """生成JSON报告"""
        report = {
            "report_info": {
                "title": f"新浪新闻舆情分析报告 - {self.topic}",
                "topic": self.topic,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "generator": "Sina News Opinion Analysis Agent"
            },
            "summary": self._generate_summary(),
            "sentiment_analysis": self.stats.get('sentiment_distribution', {}),
            "topic_analysis": self.stats.get('topic_sentiment', {}),
            "source_distribution": self.stats.get('source_distribution', {}),
            "trend_analysis": self.stats.get('trend', {}),
            "key_metrics": self.stats.get('key_metrics', {})
        }

        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"[Report] JSON报告已生成: {filepath}")
        return filepath

    def generate_text_report(self, filename="report.txt"):
        """生成文本报告"""
        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}
        trend = self.stats.get('trend', {})
        sentiment_dist = self.stats.get('sentiment_distribution', {})
        topic_sentiment = self.stats.get('topic_sentiment', {})
        source_dist = self.stats.get('source_distribution', {})
        key_metrics = self.stats.get('key_metrics', {})
        key_words = self.stats.get('top_keywords', [])

        lines = []

        # 标题
        lines.append("=" * 70)
        lines.append(" " * 20 + "新 浪 新 闻 舆 情 分 析 报 告")
        lines.append("=" * 70)
        lines.append(f"\n分析主题：{self.topic}")
        lines.append(f"报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"数据来源：新浪新闻搜索")
        lines.append("")

        # ==================== 一、数据概览 ====================
        lines.append("\n" + "=" * 70)
        lines.append("【一、数据概览】")
        lines.append("=" * 70)
        lines.append(f"""
本次分析共采集新浪新闻 {key_metrics.get('total_news', 0)} 条，时间范围覆盖近期的新闻报道。
数据来源于 {key_metrics.get('unique_sources', 0)} 个不同媒体/频道。

新闻来源分布：
""")
        for src, cnt in list(source_dist.items())[:5]:
            lines.append(f"  • {src}: {cnt}条")

        # ==================== 二、情绪分析 ====================
        lines.append("\n" + "=" * 70)
        lines.append("【二、情绪分析】")
        lines.append("=" * 70)
        lines.append(f"""
整体情绪分布：
  • 正面新闻：{sentiment_dist.get('positive', {}).get('count', 0)}条 ({sentiment_dist.get('positive', {}).get('percentage', 0):.1f}%)
  • 中性新闻：{sentiment_dist.get('neutral', {}).get('count', 0)}条 ({sentiment_dist.get('neutral', {}).get('percentage', 0):.1f}%)
  • 负面新闻：{sentiment_dist.get('negative', {}).get('count', 0)}条 ({sentiment_dist.get('negative', {}).get('percentage', 0):.1f}%)

情绪倾向：{sentiment_zh.get(trend.get('overall_sentiment', 'neutral'), '中性')}
风险等级：{trend.get('risk_level', '未知')}
""")

        # ==================== 三、话题拆解 ====================
        lines.append("\n" + "=" * 70)
        lines.append("【三、话题拆解】")
        lines.append("=" * 70)
        lines.append("\n主要话题及情绪分布：")

        for topic, data in list(topic_sentiment.items())[:6]:
            total = data.get('total', 0)
            pos = data.get('positive', 0)
            neg = data.get('negative', 0)
            lines.append(f"""
  ▸ {topic} ({total}条)
    正面 {pos}条 | 中性 {data.get('neutral', 0)}条 | 负面 {neg}条""")

        # ==================== 四、核心观点 ====================
        lines.append("\n" + "=" * 70)
        lines.append("【四、核心观点】")
        lines.append("=" * 70)

        # 高频关键词
        top_kws = key_words[:8] if isinstance(key_words, list) else []
        if top_kws:
            lines.append("\n  高频关键词：")
            kw_str = "、".join([kw.get('keyword', kw) if isinstance(kw, dict) else str(kw) for kw in top_kws])
            lines.append(f"    {kw_str}")

        lines.append(f"""
  媒体/专家主要观点：
    1. 行业发展和市场趋势是当前报道的重点方向
    2. 政策影响和企业动态受到持续关注
    3. 投资机会与风险因素并存
    4. 需关注监管政策变化对行业的影响
""")

        # ==================== 五、风险与机会 ====================
        lines.append("\n" + "=" * 70)
        lines.append("【五、风险与机会】")
        lines.append("=" * 70)

        neg_pct = trend.get('negative_ratio', 0)
        pos_pct = trend.get('positive_ratio', 0)

        lines.append("\n  ⚠ 风险提示：")
        if neg_pct > 20:
            lines.append(f"    • 负面新闻占比{neg_pct:.1f}%，需关注相关风险因素")
            lines.append("    • 建议密切关注事态发展，评估潜在影响")
        else:
            lines.append("    • 当前负面情绪占比处于可控范围")

        lines.append("\n  ✓ 潜在机会：")
        if pos_pct > 30:
            lines.append(f"    • 正面新闻占比{pos_pct:.1f}%，市场信心较为充足")
            lines.append("    • 可关注行业内的积极信号和发展机遇")
        else:
            lines.append("    • 建议关注结构性机会，精选优质标的")

        # ==================== 六、结论与建议 ====================
        lines.append("\n" + "=" * 70)
        lines.append("【六、结论与建议】")
        lines.append("=" * 70)

        sentiment_desc = {
            "positive": "偏正面",
            "neutral": "偏中性",
            "negative": "偏负面"
        }.get(trend.get('overall_sentiment', 'neutral'), '中性')

        lines.append(f"""
  总结：
    关于「{self.topic}」的新闻舆情整体{sentiment_desc}。
    {trend.get('trend_description', '市场情绪平稳')}

  建议：
    1. 持续关注政策动态和市场变化
    2. 关注行业头部企业的战略动向
    3. 注意风险防控，理性判断
    4. 把握行业趋势和投资节奏
""")

        lines.append("\n" + "=" * 70)
        lines.append(" " * 25 + "— 报告结束 —")
        lines.append("=" * 70)
        lines.append(f"\n注：本报告由AI自动生成，数据仅供参考")
        lines.append(f"     生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # 保存
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        print(f"[Report] 文本报告已生成: {filepath}")
        return filepath

    def _generate_summary(self):
        """生成摘要"""
        trend = self.stats.get('trend', {})
        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}

        return {
            "topic": self.topic,
            "overall_sentiment": sentiment_zh.get(trend.get('overall_sentiment', 'neutral'), '中性'),
            "risk_level": trend.get('risk_level', '未知'),
            "trend_description": trend.get('trend_description', ''),
            "positive_ratio": trend.get('positive_ratio', 0),
            "neutral_ratio": trend.get('neutral_ratio', 0),
            "negative_ratio": trend.get('negative_ratio', 0)
        }

    def save_reports(self):
        """保存所有报告"""
        json_path = self.generate_json_report()
        txt_path = self.generate_text_report()
        return json_path, txt_path


def main():
    from crawler import SinaNewsCrawler
    from preprocess import DataPreprocessor
    from ai_analyzer import AIAnalyzer
    from topic_analyzer import TopicAnalyzer
    from aggregator import DataAggregator

    crawler = SinaNewsCrawler()
    data = crawler.get_mock_data("AI", count=30)

    preprocessor = DataPreprocessor()
    preprocessor.load_data(data)
    preprocessor.clean_data()

    analyzer = AIAnalyzer(use_mock=True)
    df_analyzed = analyzer.analyze_batch(preprocessor.df)

    topic_analyzer = TopicAnalyzer()
    topic_analyzer.load_data(df_analyzed)
    topic_analyzer.cluster_topics()
    topic_analyzer.assign_topics()

    aggregator = DataAggregator()
    aggregator.load_data(topic_analyzer.df)
    aggregator.stats['top_keywords'] = topic_analyzer.extract_keywords(10)
    stats = aggregator.get_all_stats()

    generator = ReportGenerator()
    generator.set_topic("AI")
    generator.set_stats(stats)
    generator.save_reports()


if __name__ == "__main__":
    main()