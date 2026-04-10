"""
可视化模块 - 生成数据分析图表
"""

import matplotlib.pyplot as plt
import matplotlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OUTPUT_DIR

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False


class DataVisualizer:
    """数据可视化器"""

    def __init__(self, output_dir=None):
        self.output_dir = output_dir or OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)

    def plot_sentiment_distribution(self, stats, filename="chart.png"):
        """
        绘制情绪分布图

        Args:
            stats: 统计数据
            filename: 保存文件名

        Returns:
            str: 图表路径
        """
        sentiment_dist = stats.get('sentiment_distribution', {})
        topic_sentiment = stats.get('topic_sentiment', {})
        trend = stats.get('trend', {})

        fig, axes = plt.subplots(1, 3, figsize=(16, 5))

        # 图1: 情绪分布柱状图
        ax1 = axes[0]
        labels = ['正面', '中性', '负面']
        values = [
            sentiment_dist.get('positive', {}).get('count', 0),
            sentiment_dist.get('neutral', {}).get('count', 0),
            sentiment_dist.get('negative', {}).get('count', 0)
        ]
        colors = ['#4CAF50', '#FFC107', '#F44336']

        bars = ax1.bar(labels, values, color=colors, edgecolor='white', linewidth=2)
        for bar, val in zip(bars, values):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    str(val), ha='center', va='bottom', fontsize=12, fontweight='bold')

        ax1.set_xlabel('情绪类别', fontsize=12)
        ax1.set_ylabel('新闻数量', fontsize=12)
        ax1.set_title('新闻情绪分布', fontsize=14, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)

        # 图2: 情绪占比饼图
        ax2 = axes[1]
        percentages = [v['percentage'] for v in sentiment_dist.values()]
        explode = (0.02, 0.02, 0.02)

        wedges, texts, autotexts = ax2.pie(
            percentages,
            labels=labels,
            colors=colors,
            explode=explode,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 11}
        )

        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        ax2.set_title('情绪占比', fontsize=14, fontweight='bold')

        # 图3: 话题情绪分布
        ax3 = axes[2]
        if topic_sentiment:
            topics = list(topic_sentiment.keys())[:6]
            x = range(len(topics))

            pos_vals = [topic_sentiment[t].get('positive', {}).get('count', 0) for t in topics]
            neg_vals = [topic_sentiment[t].get('negative', {}).get('count', 0) for t in topics]

            width = 0.35
            ax3.bar([i - width/2 for i in x], pos_vals, width, label='正面', color='#4CAF50')
            ax3.bar([i + width/2 for i in x], neg_vals, width, label='负面', color='#F44336')

            ax3.set_xticks(x)
            ax3.set_xticklabels(topics, rotation=30, ha='right', fontsize=9)
            ax3.set_ylabel('新闻数量')
            ax3.set_title('各话题情绪分布', fontsize=14, fontweight='bold')
            ax3.legend()

        plt.tight_layout()

        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close()

        print(f"[Visualization] 图表已生成: {filepath}")
        return filepath

    def generate_all_charts(self, stats):
        """生成所有图表"""
        return [self.plot_sentiment_distribution(stats)]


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

    visualizer = DataVisualizer()
    visualizer.generate_all_charts(stats)


if __name__ == "__main__":
    main()