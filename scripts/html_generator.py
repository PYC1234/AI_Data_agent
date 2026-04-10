"""
HTML报告生成模块 - 生成可直接打开的HTML舆情分析报告
"""

import os
import webbrowser
from datetime import datetime
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OUTPUT_DIR


class HTMLReportGenerator:
    """HTML报告生成器"""

    def __init__(self, output_dir=None):
        self.output_dir = output_dir or OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
        self.topic = "舆情分析"
        self.stats = {}

    def set_topic(self, topic):
        """设置分析主题"""
        self.topic = topic
        return self

    def set_stats(self, stats):
        """设置统计数据"""
        self.stats = stats
        return self

    def generate_html_report(self, filename="report.html"):
        """生成HTML报告"""
        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}
        trend = self.stats.get('trend', {})
        sentiment_dist = self.stats.get('sentiment_distribution', {})
        topic_sentiment = self.stats.get('topic_sentiment', {})
        source_dist = self.stats.get('source_distribution', {})
        key_metrics = self.stats.get('key_metrics', {})
        key_words = self.stats.get('top_keywords', [])

        # 情绪数据
        pos_count = sentiment_dist.get('positive', {}).get('count', 0)
        neu_count = sentiment_dist.get('neutral', {}).get('count', 0)
        neg_count = sentiment_dist.get('negative', {}).get('count', 0)
        pos_pct = sentiment_dist.get('positive', {}).get('percentage', 0)
        neu_pct = sentiment_dist.get('neutral', {}).get('percentage', 0)
        neg_pct = sentiment_dist.get('negative', {}).get('percentage', 0)

        # 来源分布
        source_html = ""
        for src, cnt in list(source_dist.items())[:5]:
            source_html += f'<li class="list-group-item">{src} <span class="badge">{cnt}</span></li>'

        # 话题分布
        topic_html = ""
        for topic, data in list(topic_sentiment.items())[:6]:
            total = data.get('total', 0)
            pos = data.get('positive', {}).get('count', 0)
            neg = data.get('negative', {}).get('count', 0)
            topic_html += f'''
            <div class="topic-item">
                <h4>{topic} <small>({total}条)</small></h4>
                <div class="progress">
                    <div class="progress-bar progress-bar-success" style="width:{pos/total*100 if total else 0}%">{pos}</div>
                    <div class="progress-bar progress-bar-danger" style="width:{neg/total*100 if total else 0}%">{neg}</div>
                </div>
            </div>'''

        # 关键词
        keywords_html = ""
        for kw in key_words[:10]:
            kw_name = kw.get('keyword', kw) if isinstance(kw, dict) else str(kw)
            keywords_html += f'<span class="keyword-tag">{kw_name}</span>'

        html_content = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>新浪新闻舆情分析报告 - {self.topic}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: "Microsoft YaHei", "SimHei", Arial, sans-serif; background: #f5f7fa; color: #333; line-height: 1.6; }}
        .container {{ max-width: 1000px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #1a73e8, #0d47a1); color: white; padding: 40px; border-radius: 12px; text-align: center; margin-bottom: 30px; }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; font-size: 14px; }}
        .card {{ background: white; border-radius: 12px; padding: 25px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }}
        .card h2 {{ color: #1a73e8; font-size: 18px; margin-bottom: 20px; border-left: 4px solid #1a73e8; padding-left: 12px; }}
        .sentiment-cards {{ display: flex; gap: 15px; margin-bottom: 20px; }}
        .sentiment-card {{ flex: 1; padding: 20px; border-radius: 10px; text-align: center; }}
        .sentiment-card.positive {{ background: linear-gradient(135deg, #4CAF50, #2E7D32); color: white; }}
        .sentiment-card.neutral {{ background: linear-gradient(135deg, #FFC107, #FF8F00); color: white; }}
        .sentiment-card.negative {{ background: linear-gradient(135deg, #F44336, #C62828); color: white; }}
        .sentiment-card .number {{ font-size: 36px; font-weight: bold; }}
        .sentiment-card .label {{ font-size: 14px; opacity: 0.9; }}
        .sentiment-card .percent {{ font-size: 18px; margin-top: 5px; }}
        .summary-row {{ display: flex; gap: 20px; margin-bottom: 20px; }}
        .summary-item {{ flex: 1; background: #f8f9fa; padding: 15px; border-radius: 8px; text-align: center; }}
        .summary-item .value {{ font-size: 24px; font-weight: bold; color: #1a73e8; }}
        .summary-item .label {{ font-size: 12px; color: #666; }}
        .chart-container {{ text-align: center; margin: 20px 0; }}
        .chart-container img {{ max-width: 100%; border-radius: 8px; }}
        .topic-item {{ margin-bottom: 15px; }}
        .topic-item h4 {{ margin-bottom: 8px; color: #333; }}
        .topic-item small {{ color: #666; }}
        .progress {{ height: 24px; background: #e9ecef; border-radius: 12px; overflow: hidden; display: flex; }}
        .progress-bar {{ height: 100%; line-height: 24px; font-size: 12px; color: white; text-align: center; }}
        .progress-bar-success {{ background: #4CAF50; }}
        .progress-bar-danger {{ background: #F44336; }}
        .keyword-tag {{ display: inline-block; background: #e3f2fd; color: #1565C0; padding: 6px 14px; border-radius: 20px; margin: 4px; font-size: 13px; }}
        .risk-alert {{ background: #fff3cd; border: 1px solid #ffc107; border-radius: 8px; padding: 15px; margin-bottom: 15px; }}
        .risk-alert.danger {{ background: #f8d7da; border-color: #f5c2c7; }}
        .risk-alert.safe {{ background: #d1e7dd; border-color: #badbcc; }}
        .suggestion-list {{ list-style: none; }}
        .suggestion-list li {{ padding: 10px 0; border-bottom: 1px solid #eee; }}
        .suggestion-list li:last-child {{ border-bottom: none; }}
        .suggestion-list li::before {{ content: "✓"; color: #4CAF50; font-weight: bold; margin-right: 10px; }}
        .footer {{ text-align: center; padding: 20px; color: #999; font-size: 12px; }}
        .list-group-item {{ padding: 12px 15px; border-bottom: 1px solid #eee; }}
        .list-group-item:last-child {{ border-bottom: none; }}
        .badge {{ background: #1a73e8; color: white; padding: 3px 10px; border-radius: 12px; font-size: 12px; float: right; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>新浪新闻舆情分析报告</h1>
            <p>分析主题：{self.topic} | 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        </div>

        <div class="card">
            <h2>📊 情绪概览</h2>
            <div class="sentiment-cards">
                <div class="sentiment-card positive">
                    <div class="number">{pos_count}</div>
                    <div class="label">正面新闻</div>
                    <div class="percent">{pos_pct:.1f}%</div>
                </div>
                <div class="sentiment-card neutral">
                    <div class="number">{neu_count}</div>
                    <div class="label">中性新闻</div>
                    <div class="percent">{neu_pct:.1f}%</div>
                </div>
                <div class="sentiment-card negative">
                    <div class="number">{neg_count}</div>
                    <div class="label">负面新闻</div>
                    <div class="percent">{neg_pct:.1f}%</div>
                </div>
            </div>
            <div class="summary-row">
                <div class="summary-item">
                    <div class="value">{sentiment_zh.get(trend.get('overall_sentiment', 'neutral'), '中性')}</div>
                    <div class="label">整体情绪</div>
                </div>
                <div class="summary-item">
                    <div class="value">{trend.get('risk_level', '未知')}</div>
                    <div class="label">风险等级</div>
                </div>
                <div class="summary-item">
                    <div class="value">{key_metrics.get('total_news', 0)}</div>
                    <div class="label">新闻总数</div>
                </div>
                <div class="summary-item">
                    <div class="value">{key_metrics.get('unique_sources', 0)}</div>
                    <div class="label">来源数量</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>📈 情绪分布图</h2>
            <div class="chart-container">
                <img src="chart.png" alt="情绪分布图">
            </div>
        </div>

        <div class="card">
            <h2>📰 新闻来源分布</h2>
            <ul class="list-group-item">
                {source_html}
            </ul>
        </div>

        <div class="card">
            <h2>💬 话题分析</h2>
            {topic_html}
        </div>

        <div class="card">
            <h2>🔑 高频关键词</h2>
            <div style="margin-top: 15px;">
                {keywords_html}
            </div>
        </div>

        <div class="card">
            <h2>⚠️ 风险与机会</h2>
            <div class="risk-alert {'danger' if trend.get('negative_ratio', 0) > 20 else 'safe'}">
                <strong>风险提示：</strong>
                {'负面新闻占比较高，需关注相关风险因素' if trend.get('negative_ratio', 0) > 20 else '当前负面情绪占比处于可控范围'}
            </div>
            <div class="risk-alert safe">
                <strong>潜在机会：</strong>
                {'正面情绪占比高，市场信心充足' if trend.get('positive_ratio', 0) > 30 else '建议关注结构性机会，精选优质标的'}
            </div>
        </div>

        <div class="card">
            <h2>💡 结论与建议</h2>
            <div style="margin-bottom: 15px;">
                <strong>总结：</strong>关于「{self.topic}」的新闻舆情整体{sentiment_zh.get(trend.get('overall_sentiment', 'neutral'), '中性')}，
                {trend.get('trend_description', '市场情绪平稳')}
            </div>
            <ul class="suggestion-list">
                <li>持续关注政策动态和市场变化</li>
                <li>关注行业头部企业的战略动向</li>
                <li>注意风险防控，理性判断</li>
                <li>把握行业趋势和投资节奏</li>
            </ul>
        </div>

        <div class="footer">
            本报告由AI自动生成，数据仅供参考 | 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
</body>
</html>'''

        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        print(f"[HTML Report] HTML报告已生成: {filepath}")
        return filepath

    def open_in_browser(self, filepath):
        """在浏览器中打开"""
        abs_path = os.path.abspath(filepath)
        webbrowser.open(f'file:///{abs_path.replace(os.sep, "/")}')
        return abs_path


def main():
    from aggregator import DataAggregator
    import pandas as pd

    # 模拟数据
    data = {
        "sentiment": ["positive"] * 18 + ["neutral"] * 27 + ["negative"] * 15,
        "topic": ["市场趋势"] * 20 + ["技术创新"] * 15 + ["其他"] * 25,
        "source": ["新浪财经"] * 30 + ["新浪证券"] * 20 + ["市场资讯"] * 10
    }
    df = pd.DataFrame(data)

    aggregator = DataAggregator()
    aggregator.load_data(df)
    stats = aggregator.get_all_stats()

    generator = HTMLReportGenerator()
    generator.set_topic("AI")
    generator.set_stats(stats)
    path = generator.generate_html_report()
    generator.open_in_browser(path)


if __name__ == "__main__":
    main()
