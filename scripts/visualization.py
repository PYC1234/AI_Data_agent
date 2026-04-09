"""
可视化模块 - 生成数据分析图表
支持情绪分布柱状图、饼图等多种图表
"""

import matplotlib.pyplot as plt
import matplotlib
import os
from config import OUTPUT_DIR

# 设置中文字体支持
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False


class DataVisualizer:
    """
    数据可视化器 - 生成分析图表
    """

    def __init__(self, output_dir=None):
        """
        初始化可视化器

        Args:
            output_dir: 输出目录路径
        """
        self.output_dir = output_dir or OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)

        # 颜色配置
        self.colors = {
            "positive": "#4CAF50",  # 绿色
            "neutral": "#FFC107",   # 黄色
            "negative": "#F44336"   # 红色
        }
        self.topic = None

    def plot_sentiment_distribution(self, stats, filename="chart.png", topic=None):
        """
        绘制情绪分布图

        Args:
            stats: 统计数据
            filename: 保存文件名
            topic: 分析主题

        Returns:
            str: 图表保存路径
        """
        self.topic = topic or "舆情主题"
        distribution = stats.get("sentiment_distribution", {})

        labels = []
        sizes = []
        colors = []

        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}

        for sentiment in ["positive", "neutral", "negative"]:
            if sentiment in distribution:
                labels.append(sentiment_zh[sentiment])
                sizes.append(distribution[sentiment]["count"])
                colors.append(self.colors[sentiment])

        # 创建图表
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        # 左图：柱状图
        ax1 = axes[0]
        bars = ax1.bar(labels, sizes, color=colors, edgecolor='white', linewidth=2)

        # 添加数值标签
        for bar, size in zip(bars, sizes):
            height = bar.get_height()
            ax1.annotate(f'{size}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),
                        textcoords="offset points",
                        ha='center', va='bottom',
                        fontsize=12, fontweight='bold')

        ax1.set_xlabel('情绪类别', fontsize=12)
        ax1.set_ylabel('评论数量', fontsize=12)
        ax1.set_title('情绪分布柱状图', fontsize=14, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)

        # 右图：饼图
        ax2 = axes[1]
        percentages = [s / sum(sizes) * 100 for s in sizes]
        explode = (0.02, 0.02, 0.02)

        wedges, texts, autotexts = ax2.pie(
            sizes,
            explode=explode,
            labels=labels,
            colors=colors,
            autopct=lambda pct: f'{pct:.1f}%',
            startangle=90,
            textprops={'fontsize': 11}
        )

        # 设置百分比文字加粗
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(11)

        ax2.set_title('情绪占比饼图', fontsize=14, fontweight='bold')

        # 添加总数据量注释
        total = sum(sizes)
        fig.suptitle(f'『{self.topic}』舆情分析 - 情绪分布概览 (总计: {total}条数据)',
                    fontsize=16, fontweight='bold', y=1.02)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight',
                   facecolor='white', edgecolor='none')

        print(f"[Visualization] 图表已生成: {filepath}")

        plt.close()

        return filepath

    def plot_category_sentiment(self, stats, filename="category_chart.png", topic=None):
        """
        绘制分类别情绪分布图

        Args:
            stats: 统计数据
            filename: 保存文件名
            topic: 分析主题

        Returns:
            str: 图表保存路径
        """
        self.topic = topic or "舆情主题"
        category_sentiment = stats.get("category_sentiment", {})

        if not category_sentiment:
            print("[Visualization] 无分类别数据，跳过类别图表生成")
            return None

        categories = list(category_sentiment.keys())
        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}

        # 准备数据
        positive_vals = [category_sentiment[c].get("positive", {}).get("percentage", 0) for c in categories]
        neutral_vals = [category_sentiment[c].get("neutral", {}).get("percentage", 0) for c in categories]
        negative_vals = [category_sentiment[c].get("negative", {}).get("percentage", 0) for c in categories]

        # 创建图表
        fig, ax = plt.subplots(figsize=(12, 6))

        x = range(len(categories))
        width = 0.25

        bars1 = ax.bar([i - width for i in x], positive_vals, width,
                      label='正面', color=self.colors["positive"])
        bars2 = ax.bar(x, neutral_vals, width,
                      label='中性', color=self.colors["neutral"])
        bars3 = ax.bar([i + width for i in x], negative_vals, width,
                      label='负面', color=self.colors["negative"])

        # 添加数值标签
        def add_labels(bars):
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.annotate(f'{height:.0f}%',
                               xy=(bar.get_x() + bar.get_width() / 2, height),
                               xytext=(0, 3),
                               textcoords="offset points",
                               ha='center', va='bottom', fontsize=8)

        add_labels(bars1)
        add_labels(bars2)
        add_labels(bars3)

        ax.set_xlabel('数据类别', fontsize=12)
        ax.set_ylabel('占比 (%)', fontsize=12)
        ax.set_title(f'『{self.topic}』各领域情绪分布对比', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=11)
        ax.legend(loc='upper right')
        ax.grid(axis='y', alpha=0.3)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight',
                   facecolor='white', edgecolor='none')

        print(f"[Visualization] 类别图表已生成: {filepath}")

        plt.close()

        return filepath

    def plot_keyword_frequency(self, stats, filename="keyword_chart.png", topic=None):
        """
        绘制关键词词频图

        Args:
            stats: 统计数据
            filename: 保存文件名
            topic: 分析主题

        Returns:
            str: 图表保存路径
        """
        self.topic = topic or "舆情主题"
        top_keywords = stats.get("top_keywords", [])

        if not top_keywords:
            print("[Visualization] 无关键词数据，跳过词频图表生成")
            return None

        # 取前15个关键词
        keywords = [kw["keyword"] for kw in top_keywords[:15]]
        counts = [kw["count"] for kw in top_keywords[:15]]

        # 创建图表
        fig, ax = plt.subplots(figsize=(12, 8))

        y_pos = range(len(keywords))
        bars = ax.barh(y_pos, counts, color='#2196F3', edgecolor='white')

        # 添加数值标签
        for bar, count in zip(bars, counts):
            ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                   str(count), va='center', fontsize=10)

        ax.set_yticks(y_pos)
        ax.set_yticklabels(keywords, fontsize=11)
        ax.invert_yaxis()  # 最高频的在顶部
        ax.set_xlabel('出现频次', fontsize=12)
        ax.set_title(f'『{self.topic}』高频关键词分布 (Top 15)', fontsize=14, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)

        plt.tight_layout()

        # 保存图表
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight',
                   facecolor='white', edgecolor='none')

        print(f"[Visualization] 关键词图表已生成: {filepath}")

        plt.close()

        return filepath

    def generate_all_charts(self, stats, topic=None):
        """
        生成所有图表

        Args:
            stats: 统计数据
            topic: 分析主题

        Returns:
            list: 所有图表路径
        """
        chart_paths = []

        # 情绪分布图（主图）
        main_chart = self.plot_sentiment_distribution(stats, topic=topic)
        if main_chart:
            chart_paths.append(main_chart)

        # 分类别情绪图
        category_chart = self.plot_category_sentiment(stats, topic=topic)
        if category_chart:
            chart_paths.append(category_chart)

        # 关键词词频图
        keyword_chart = self.plot_keyword_frequency(stats, topic=topic)
        if keyword_chart:
            chart_paths.append(keyword_chart)

        return chart_paths


def main():
    """模块测试入口"""
    from aggregator import DataAggregator
    import pandas as pd

    # 模拟数据
    data = {
        "text_clean": ["茅台相关评论" + str(i) for i in range(60)],
        "sentiment": ["positive"] * 18 + ["neutral"] * 27 + ["negative"] * 15,
        "keywords": [["股价", "业绩", "价值", "投资", "增长"] for _ in range(60)],
        "category": ["金融"] * 20 + ["媒体"] * 20 + ["电商"] * 20
    }
    df = pd.DataFrame(data)

    # 聚合分析
    aggregator = DataAggregator()
    aggregator.load_data(df)
    stats = aggregator.get_all_stats()

    # 生成图表
    visualizer = DataVisualizer()
    chart_paths = visualizer.generate_all_charts(stats, topic="茅台")

    print("\n=== 生成图表列表 ===")
    for path in chart_paths:
        print(f"  - {path}")


if __name__ == "__main__":
    main()
