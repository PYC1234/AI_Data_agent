"""
报告生成模块 - 自动生成JSON和文本分析报告
生成符合商业分析规范的结构化报告
"""

import json
import os
from datetime import datetime
from config import OUTPUT_DIR


class ReportGenerator:
    """
    报告生成器 - 生成结构化分析报告
    支持JSON和文本两种格式
    """

    def __init__(self, output_dir=None):
        """
        初始化报告生成器

        Args:
            output_dir: 输出目录路径
        """
        self.output_dir = output_dir or OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)

        self.report_data = {}
        self.stats_data = {}
        self.topic = None

    def set_stats(self, stats):
        """
        设置统计数据

        Args:
            stats: DataAggregator计算的统计数据

        Returns:
            self
        """
        self.stats_data = stats
        return self

    def generate_json_report(self, filename="report.json", topic=None):
        """
        生成JSON格式报告

        Args:
            filename: 文件名
            topic: 分析主题

        Returns:
            str: 报告文件路径
        """
        report = {
            "report_info": {
                "title": f"AI舆情分析报告 - {topic or '通用'}",
                "topic": topic or "通用",
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "generator": "AI Data Analyst Agent"
            },
            "summary": self._generate_summary(topic),
            "sentiment_analysis": self.stats_data.get("sentiment_distribution", {}),
            "category_analysis": self.stats_data.get("category_sentiment", {}),
            "keywords_analysis": {
                "top_keywords": self.stats_data.get("top_keywords", []),
                "by_sentiment": self.stats_data.get("keyword_by_sentiment", {})
            },
            "trend_analysis": self.stats_data.get("trend", {})
        }

        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

        print(f"[Report] JSON报告已生成: {filepath}")
        return filepath

    def generate_text_report(self, filename="report.txt", topic=None):
        """
        生成文本格式报告（类似商业研究报告）

        Args:
            filename: 文件名
            topic: 分析主题

        Returns:
            str: 报告文件路径
        """
        self.topic = topic or "某主题"

        report_lines = []

        # 报告标题
        report_lines.append("=" * 70)
        report_lines.append(" " * 15 + f"AI 舆 情 分 析 报 告")
        report_lines.append("=" * 70)
        report_lines.append(f"\n分析主题: {self.topic}")
        report_lines.append(f"报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append(f"数据来源: 多平台舆情数据采集")
        report_lines.append("")

        # ==================== 核心结论 ====================
        report_lines.append("\n" + "=" * 70)
        report_lines.append("【核心结论】")
        report_lines.append("=" * 70)

        trend = self.stats_data.get("trend", {})
        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}

        dominant = trend.get("overall_sentiment", "neutral")
        confidence = trend.get("confidence", 0) * 100
        trend_desc = trend.get("trend_description", "")

        report_lines.append(f"\n本次分析针对主题『{self.topic}』进行舆情数据采集和AI智能分析，")
        report_lines.append("基于多维度数据得出以下核心结论：\n")

        report_lines.append(f"1. 整体情绪偏向: {sentiment_zh.get(dominant, '中性')}")
        report_lines.append(f"   - 正面评价占比: {trend.get('positive_ratio', 0):.1f}%")
        report_lines.append(f"   - 中性评价占比: {trend.get('neutral_ratio', 0):.1f}%")
        report_lines.append(f"   - 负面评价占比: {trend.get('negative_ratio', 0):.1f}%")
        report_lines.append(f"   - 分析信心度: {confidence:.1f}%")

        report_lines.append(f"\n2. 趋势判断: {trend_desc}")

        # ==================== 关键驱动因素 ====================
        report_lines.append("\n" + "=" * 70)
        report_lines.append("【关键驱动因素】")
        report_lines.append("=" * 70)

        top_keywords = self.stats_data.get("top_keywords", [])[:10]
        if top_keywords:
            report_lines.append(f"\n影响『{self.topic}』评价的主要因素（按影响力排序）：")
            for i, kw in enumerate(top_keywords[:7], 1):
                report_lines.append(f"   {i}. {kw['keyword']} (出现频次: {kw['count']})")

            # 分类别分析驱动因素
            category_sentiment = self.stats_data.get("category_sentiment", {})
            if category_sentiment:
                report_lines.append(f"\n分领域驱动因素分析：")
                for category, sentiment_data in category_sentiment.items():
                    # 找出该类别的主导情绪
                    max_sent = "neutral"
                    max_count = 0
                    for sent in ["positive", "neutral", "negative"]:
                        cnt = sentiment_data.get(sent, {}).get("count", 0)
                        if cnt > max_count:
                            max_count = cnt
                            max_sent = sent

                    total = sentiment_data.get("total", 0)
                    dominant_zh = sentiment_zh.get(max_sent, "中性")
                    report_lines.append(f"   • {category}领域: 共{total}条数据，整体情绪{dominant_zh}")

        # ==================== 风险提示 ====================
        report_lines.append("\n" + "=" * 70)
        report_lines.append("【风险提示】")
        report_lines.append("=" * 70)

        negative_ratio = trend.get("negative_ratio", 0)
        positive_ratio = trend.get("positive_ratio", 0)

        report_lines.append(f"\n基于主题『{self.topic}』的舆情数据分析，需关注以下风险点：")

        if negative_ratio > 30:
            report_lines.append(f"\n⚠ 高负面情绪占比 ({negative_ratio:.1f}%)")
            report_lines.append("   建议：深入分析负面评价的具体原因，及时响应用户反馈")

        if negative_ratio > positive_ratio:
            report_lines.append(f"\n⚠ 负面评价多于正面评价")
            report_lines.append("   建议：检查产品/服务质量，评估竞争对手优势")

        # 基于关键词分析风险
        keyword_by_sentiment = self.stats_data.get("keyword_by_sentiment", {})
        negative_keywords = keyword_by_sentiment.get("negative", {})
        if negative_keywords:
            top_negative_kw = list(negative_keywords.items())[:3]
            if any(v > 3 for k, v in top_negative_kw):
                report_lines.append(f"\n⚠ 高频负面关联词: {', '.join([k for k, v in top_negative_kw])}")
                report_lines.append("   建议：针对这些问题进行专项改进")

        if negative_ratio <= 20 and positive_ratio >= negative_ratio:
            report_lines.append("\n✓ 当前舆情风险整体可控")
            report_lines.append("   建议：继续保持现有优势，关注用户满意度")

        # ==================== 建议 ====================
        report_lines.append("\n" + "=" * 70)
        report_lines.append("【建议】")
        report_lines.append("=" * 70)

        report_lines.append(f"\n基于主题『{self.topic}』的舆情分析，提出以下建议：")

        # 根据整体情绪给出建议
        if dominant == "positive":
            report_lines.append("\n✓ 正面情绪主导，建议：")
            report_lines.append("   1. 总结成功经验，保持产品/服务质量")
            report_lines.append("   2. 加强正面口碑传播，扩大影响力")
            report_lines.append("   3. 关注用户持续需求，提升用户体验")
        elif dominant == "negative":
            report_lines.append("\n⚠ 负面情绪需关注，建议：")
            report_lines.append("   1. 建立快速响应机制，及时处理用户投诉")
            report_lines.append("   2. 分析负面原因，制定改进计划")
            report_lines.append("   3. 加强服务质量培训，提升用户满意度")
        else:
            report_lines.append("\n○ 中性情绪为主，建议：")
            report_lines.append("   1. 挖掘用户潜在需求，寻找突破点")
            report_lines.append("   2. 优化产品/服务细节，提升用户体验")
            report_lines.append("   3. 加强品牌建设，建立差异化优势")

        # 关键词相关建议
        if top_keywords:
            keywords_str = ', '.join([kw['keyword'] for kw in top_keywords[:5]])
            report_lines.append(f"\n✓ 重点关注关键词: {keywords_str}")

        # ==================== 数据附注 ====================
        report_lines.append("\n" + "=" * 70)
        report_lines.append("【数据附注】")
        report_lines.append("=" * 70)

        category_sentiment = self.stats_data.get("category_sentiment", {})
        total_records = sum(cat.get("total", 0) for cat in category_sentiment.values())

        report_lines.append(f"\n• 分析主题: {self.topic}")
        report_lines.append(f"• 分析数据总量: {total_records} 条")
        report_lines.append(f"• 数据覆盖领域: {', '.join(category_sentiment.keys()) if category_sentiment else '通用'}")
        report_lines.append(f"• 分析时间范围: 近7天")

        report_lines.append("\n" + "=" * 70)
        report_lines.append(" " * 25 + "报告结束")
        report_lines.append("=" * 70)

        report_lines.append(f"\n注：本报告由AI数据分析智能体针对『{self.topic}』自动生成，数据仅供参考")
        report_lines.append("     具体决策请结合实际情况和专业判断")

        # 写入文件
        report_content = "\n".join(report_lines)
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report_content)

        print(f"[Report] 文本报告已生成: {filepath}")
        return filepath

    def _generate_summary(self, topic=None):
        """
        生成报告摘要

        Args:
            topic: 分析主题

        Returns:
            dict: 摘要信息
        """
        trend = self.stats_data.get("trend", {})
        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}

        summary = {
            "topic": topic or "通用",
            "overall_sentiment": sentiment_zh.get(
                trend.get("overall_sentiment", "neutral"),
                "中性"
            ),
            "confidence": f"{trend.get('confidence', 0) * 100:.1f}%",
            "positive_ratio": f"{trend.get('positive_ratio', 0):.1f}%",
            "neutral_ratio": f"{trend.get('neutral_ratio', 0):.1f}%",
            "negative_ratio": f"{trend.get('negative_ratio', 0):.1f}%",
            "trend_description": trend.get("trend_description", ""),
            "top_keywords": [
                kw["keyword"] for kw in self.stats_data.get("top_keywords", [])[:5]
            ]
        }

        return summary

    def save_reports(self, topic=None):
        """
        保存所有报告

        Args:
            topic: 分析主题

        Returns:
            tuple: (json_path, txt_path)
        """
        json_path = self.generate_json_report(topic=topic)
        txt_path = self.generate_text_report(topic=topic)

        return json_path, txt_path


def main():
    """模块测试入口"""
    from aggregator import DataAggregator
    import pandas as pd

    # 模拟数据
    data = {
        "text_clean": ["茅台股价表现强劲" + str(i) for i in range(60)],
        "sentiment": ["positive"] * 22 + ["neutral"] * 28 + ["negative"] * 10,
        "keywords": [["股价", "业绩", "价值", "投资", "增长"]] * 60,
        "category": ["金融"] * 30 + ["媒体"] * 30
    }
    df = pd.DataFrame(data)

    # 聚合分析
    aggregator = DataAggregator()
    aggregator.load_data(df)
    stats = aggregator.get_all_stats()

    # 生成报告
    generator = ReportGenerator()
    generator.set_stats(stats)
    generator.save_reports(topic="茅台")


if __name__ == "__main__":
    main()
