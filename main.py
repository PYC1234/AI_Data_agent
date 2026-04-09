"""
AI数据分析智能体 - 主程序入口
输入主题 → 自动爬取 → 生成HTML报告 → 浏览器打开
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

from scripts.crawler import DataCrawler
from scripts.preprocess import DataPreprocessor
from scripts.ai_analyzer import AIAnalyzer
from scripts.aggregator import DataAggregator
from scripts.html_generator import HTMLReportGenerator
import config


def print_banner():
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║          AI Data Analyst Agent - 舆情分析智能体               ║
    ║                                                               ║
    ║          输入主题 → 自动分析 → HTML报告                      ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def run_analysis(topic=None, data_count=50, use_mock=None, use_real_crawl=True, open_browser=True):
    """执行完整分析流程"""
    print_banner()

    if use_mock is None:
        use_mock = config.USE_MOCK

    mode_str = "Mock模式" if use_mock else "API模式 (通义千问)"
    data_source = "真实爬取" if use_real_crawl else "模拟数据"

    print(f"[配置] 数据源: {data_source}")
    print(f"[配置] 分析模式: {mode_str}")
    print(f"[配置] 主题: {topic}")
    print("=" * 60)

    try:
        # 步骤1: 数据采集
        print("\n[1/5] 数据采集中...")
        crawler = DataCrawler()
        crawler.save_to_file(
            filepath=config.RAW_DATA_PATH,
            topic=topic,
            count=data_count,
            use_real_data=use_real_crawl
        )
        print(f"[完成] 获取 {len(crawler.data)} 条数据")

        # 步骤2: 数据清洗
        print("\n[2/5] 数据清洗中...")
        preprocessor = DataPreprocessor()
        preprocessor.load_data(crawler.data)
        preprocessor.clean_data()
        preprocessor.add_metadata()
        print(f"[完成] 清洗后 {len(preprocessor.df)} 条")

        # 步骤3: AI分析
        print("\n[3/5] AI分析中...")
        analyzer = AIAnalyzer(use_mock=use_mock)
        analyzed_df = analyzer.analyze_batch(preprocessor.df, text_column="text_clean")
        print(f"[完成] 分析 {len(analyzed_df)} 条数据")

        # 步骤4: 聚合统计
        print("\n[4/5] 聚合分析中...")
        aggregator = DataAggregator()
        aggregator.load_data(analyzed_df)
        stats = aggregator.get_all_stats()

        trend = stats["trend"]
        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}
        print(f"[完成] 情绪: {sentiment_zh.get(trend['overall_sentiment'], '中性')}")

        # 步骤5: 生成HTML报告
        print("\n[5/5] 生成HTML报告中...")
        html_generator = HTMLReportGenerator()
        html_generator.set_topic(topic or "热搜话题")
        html_generator.set_stats(stats)
        html_path = html_generator.generate_html_report()

        if open_browser:
            html_generator.open_in_browser(html_path)
            print(f"[完成] 报告已打开")

        # 打印摘要
        print("\n" + "=" * 60)
        print("🎉 分析完成!")
        print("=" * 60)
        print(f"  主题: {topic}")
        print(f"  整体情绪: {sentiment_zh.get(trend['overall_sentiment'], '中性')}")
        print(f"  正面: {trend['positive_ratio']:.1f}%  |  中性: {trend['neutral_ratio']:.1f}%  |  负面: {trend['negative_ratio']:.1f}%")
        print(f"  报告: {html_path}")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(description="AI舆情分析智能体")
    parser.add_argument("--topic", "-t", type=str, default="热搜话题", help="舆情主题")
    parser.add_argument("--count", "-n", type=int, default=50, help="数据条数")
    parser.add_argument("--api", action="store_true", help="使用API模式")
    parser.add_argument("--mock", action="store_true", help="使用Mock模式")
    parser.add_argument("--real-crawl", action="store_true", help="真实爬取")
    parser.add_argument("--no-browser", action="store_true", help="不打开浏览器")

    args = parser.parse_args()

    # 确定模式
    use_mock = args.mock if args.mock else not args.api
    use_real_crawl = args.real_crawl

    success = run_analysis(
        topic=args.topic,
        data_count=args.count,
        use_mock=use_mock,
        use_real_crawl=use_real_crawl,
        open_browser=not args.no_browser
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
