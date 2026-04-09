"""
HTML报告生成模块 - 生成可直接打开的HTML舆情分析报告
"""

import os
import webbrowser
from datetime import datetime
from config import OUTPUT_DIR


class HTMLReportGenerator:
    """HTML报告生成器"""

    def __init__(self, output_dir=None):
        self.output_dir = output_dir or OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
        self.topic = "舆情分析"

    def set_topic(self, topic):
        """设置分析主题"""
        self.topic = topic
        return self

    def set_stats(self, stats):
        """设置统计数据"""
        self.stats = stats
        return self

    def _generate_category_html(self, category_sentiment):
        """生成分类统计HTML"""
        items = []
        for cat, sent in list(category_sentiment.items())[:4]:
            total = sent.get("total", 0)
            positive_pct = sent.get("positive", {}).get("percentage", 0)
            positive_count = sent.get("positive", {}).get("count", 0)
            items.append(f'''
                <div class="category-item">
                    <h4>{cat}</h4>
                    <div>共{total}条 | 正面{positive_count}条</div>
                    <div style="color: #4CAF50; margin-top:5px;">正面占比 {positive_pct:.0f}%</div>
                </div>
            ''')
        return "".join(items)

    def _generate_keyword_html(self, top_keywords):
        """生成关键词HTML"""
        items = []
        for kw in top_keywords:
            items.append(f'<span class="keyword">{kw["keyword"]}<span class="count">({kw["count"]})</span></span>')
        return "".join(items)

    def _generate_risk_html(self, keyword_by_sentiment):
        """生成风险提示HTML"""
        negative_kws = keyword_by_sentiment.get("negative", {})
        if negative_kws:
            items = []
            for k, v in list(negative_kws.items())[:3]:
                items.append(f'<li>高频负面关联词: {k} (出现{v}次)</li>')
            return "".join(items)
        return '<li>当前舆情风险整体可控</li>'

    def _generate_suggestion_html(self, top_keywords):
        """生成建议HTML"""
        items = []
        for kw in top_keywords[:3]:
            items.append(f'<li>重点关注: {kw["keyword"]}</li>')
        return "".join(items)

    def generate_html_report(self, filename="report.html"):
        """
        生成HTML报告

        Args:
            filename: 文件名

        Returns:
            str: HTML文件路径
        """
        filepath = os.path.join(self.output_dir, filename)

        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}
        trend = self.stats.get("trend", {})
        distribution = self.stats.get("sentiment_distribution", {})
        top_keywords = self.stats.get("top_keywords", [])[:10]
        category_sentiment = self.stats.get("category_sentiment", {})
        keyword_by_sentiment = self.stats.get("keyword_by_sentiment", {})

        dominant = sentiment_zh.get(trend.get("overall_sentiment", "neutral"), "中性")
        positive_pct = trend.get("positive_ratio", 0)
        neutral_pct = trend.get("neutral_ratio", 0)
        negative_pct = trend.get("negative_ratio", 0)

        # 风险等级
        if negative_pct < 20:
            risk_level = "低风险"
            risk_color = "#4CAF50"
        elif negative_pct < 40:
            risk_level = "中风险"
            risk_color = "#FF9800"
        else:
            risk_level = "高风险"
            risk_color = "#F44336"

        html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>舆情分析报告 - {self.topic}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{
            background: white;
            border-radius: 16px;
            padding: 40px;
            margin-bottom: 24px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .header h1 {{
            font-size: 2.5em;
            color: #1a1a2e;
            margin-bottom: 10px;
        }}
        .header .subtitle {{
            color: #666;
            font-size: 1.1em;
        }}
        .topic-badge {{
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 8px 24px;
            border-radius: 50px;
            font-size: 1.2em;
            margin-top: 20px;
        }}
        .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 24px; }}
        .card {{
            background: white;
            border-radius: 16px;
            padding: 30px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }}
        .card h2 {{
            font-size: 1.3em;
            color: #1a1a2e;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #f0f0f0;
        }}
        .sentiment-bar {{ display: flex; height: 40px; border-radius: 20px; overflow: hidden; margin: 20px 0; }}
        .sentiment-bar .positive {{ background: #4CAF50; transition: width 0.5s; }}
        .sentiment-bar .neutral {{ background: #FFC107; transition: width 0.5s; }}
        .sentiment-bar .negative {{ background: #F44336; transition: width 0.5s; }}
        .sentiment-legend {{ display: flex; justify-content: space-around; margin-top: 15px; }}
        .sentiment-legend .item {{ text-align: center; }}
        .sentiment-legend .value {{ font-size: 1.5em; font-weight: bold; }}
        .sentiment-legend .label {{ color: #666; font-size: 0.9em; }}
        .positive .value {{ color: #4CAF50; }}
        .neutral .value {{ color: #FFC107; }}
        .negative .value {{ color: #F44336; }}
        .risk-badge {{
            display: inline-block;
            padding: 8px 20px;
            border-radius: 8px;
            color: white;
            font-weight: bold;
            font-size: 1.1em;
            background: {risk_color};
        }}
        .keyword-cloud {{ display: flex; flex-wrap: wrap; gap: 10px; }}
        .keyword {{
            background: #f5f5f5;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.95em;
            color: #333;
        }}
        .keyword .count {{
            color: #667eea;
            font-weight: bold;
            margin-left: 5px;
        }}
        .trend-text {{
            font-size: 1.1em;
            line-height: 1.8;
            color: #333;
        }}
        .suggestion-list {{ list-style: none; }}
        .suggestion-list li {{
            padding: 12px 0;
            border-bottom: 1px solid #f0f0f0;
            line-height: 1.6;
        }}
        .suggestion-list li:last-child {{ border-bottom: none; }}
        .suggestion-list li::before {{
            content: "✓ ";
            color: #4CAF50;
            font-weight: bold;
        }}
        .risk-list li::before {{
            content: "⚠ ";
            color: #FF9800;
        }}
        .footer {{
            text-align: center;
            color: white;
            margin-top: 24px;
            padding: 20px;
            font-size: 0.9em;
        }}
        .chart-placeholder {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            border-radius: 12px;
            padding: 40px;
            text-align: center;
            color: #666;
        }}
        .pie-chart {{
            width: 200px;
            height: 200px;
            border-radius: 50%;
            background: conic-gradient(
                #4CAF50 0deg {positive_pct * 3.6}deg,
                #FFC107 {positive_pct * 3.6}deg {(positive_pct + neutral_pct) * 3.6}deg,
                #F44336 {(positive_pct + neutral_pct) * 3.6}deg 360deg
            );
            margin: 20px auto;
            position: relative;
        }}
        .pie-center {{
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            width: 100px;
            height: 100px;
            background: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 1.2em;
            color: #333;
        }}
        .category-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; }}
        .category-item {{
            background: #f9f9f9;
            padding: 15px;
            border-radius: 10px;
        }}
        .category-item h4 {{ color: #667eea; margin-bottom: 8px; }}
        .category-item .bar {{
            height: 8px;
            background: #e0e0e0;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 8px;
        }}
        .category-item .bar-fill {{
            height: 100%;
            border-radius: 4px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 舆情分析报告</h1>
            <p class="subtitle">生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <div class="topic-badge">#{self.topic}#</div>
        </div>

        <div class="cards">
            <div class="card">
                <h2>🎯 核心结论</h2>
                <div style="text-align: center; margin: 20px 0;">
                    <div style="font-size: 3em; font-weight: bold; color: #667eea;">{dominant}</div>
                    <div style="color: #666; margin-top: 10px;">整体情绪偏向</div>
                </div>
                <div style="text-align: center;">
                    <span class="risk-badge">{risk_level}</span>
                </div>
                <div style="margin-top: 20px; padding: 15px; background: #f9f9f9; border-radius: 10px;">
                    <p class="trend-text">{trend.get('trend_description', '暂无趋势描述')}</p>
                </div>
            </div>

            <div class="card">
                <h2>📈 情绪分布</h2>
                <div class="pie-chart">
                    <div class="pie-center">{int(positive_pct + neutral_pct + negative_pct)}%</div>
                </div>
                <div class="sentiment-legend">
                    <div class="item positive">
                        <div class="value">{positive_pct:.1f}%</div>
                        <div class="label">正面</div>
                    </div>
                    <div class="item neutral">
                        <div class="value">{neutral_pct:.1f}%</div>
                        <div class="label">中性</div>
                    </div>
                    <div class="item negative">
                        <div class="value">{negative_pct:.1f}%</div>
                        <div class="label">负面</div>
                    </div>
                </div>
                <div class="sentiment-bar" style="margin-top: 20px;">
                    <div class="positive" style="width: {positive_pct}%;"></div>
                    <div class="neutral" style="width: {neutral_pct}%;"></div>
                    <div class="negative" style="width: {negative_pct}%;"></div>
                </div>
            </div>

            <div class="card">
                <h2>🔑 高频关键词</h2>
                <div class="keyword-cloud">
                    {self._generate_keyword_html(top_keywords)}
                </div>
            </div>

            <div class="card">
                <h2>📋 风险提示</h2>
                <ul class="suggestion-list risk-list">
                    {self._generate_risk_html(keyword_by_sentiment)}
                </ul>
            </div>

            <div class="card">
                <h2>💡 建议措施</h2>
                <ul class="suggestion-list">
                    {self._generate_suggestion_html(top_keywords)}
                </ul>
            </div>

            <div class="card">
                <h2>📊 分类统计</h2>
                <div class="category-grid">
                    {self._generate_category_html(category_sentiment)}
                </div>
            </div>
        </div>

        <div class="footer">
            <p>本报告由 AI Data Analyst Agent 自动生成 | 数据仅供参考</p>
            <p>分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"[HTML Report] 已生成HTML报告: {filepath}")
        return filepath

    def open_in_browser(self, filepath=None):
        """
        在浏览器中打开HTML报告

        Args:
            filepath: 文件路径
        """
        if filepath is None:
            filepath = os.path.join(self.output_dir, "report.html")

        # 使用绝对路径
        abs_path = os.path.abspath(filepath)
        url = f"file://{abs_path}"

        print(f"[HTML Report] 正在打开浏览器...")
        webbrowser.open(url)

        return url


def generate_and_open_report(topic, stats):
    """
    生成报告并在浏览器中打开

    Args:
        topic: 分析主题
        stats: 统计数据
    """
    generator = HTMLReportGenerator()
    generator.set_topic(topic)
    generator.set_stats(stats)
    filepath = generator.generate_html_report()
    generator.open_in_browser(filepath)
    return filepath


def main():
    """测试"""
    from aggregator import DataAggregator
    import pandas as pd

    # 模拟数据
    data = {
        "text_clean": ["测试文本" + str(i) for i in range(50)],
        "sentiment": ["positive"] * 20 + ["neutral"] * 22 + ["negative"] * 8,
        "keywords": [["产品", "质量", "服务", "价格", "体验"] for _ in range(50)],
        "category": ["电商"] * 20 + ["金融"] * 20 + ["互联网"] * 10
    }
    df = pd.DataFrame(data)

    aggregator = DataAggregator()
    aggregator.load_data(df)
    stats = aggregator.get_all_stats()

    generate_and_open_report("茅台", stats)


if __name__ == "__main__":
    main()
