"""
新浪新闻舆情分析Agent - 主程序
输入关键词 → 抓取新闻 → AI分析 → 生成报告
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

from scripts.crawler import SinaNewsCrawler
from scripts.preprocess import DataPreprocessor
from scripts.ai_analyzer import AIAnalyzer
from scripts.topic_analyzer import TopicAnalyzer
from scripts.aggregator import DataAggregator
from scripts.report_generator import ReportGenerator
from scripts.visualization import DataVisualizer
from scripts.html_generator import HTMLReportGenerator
import config


def print_banner():
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║          Sina News Opinion Analysis Agent                     ║
    ║          新浪新闻舆情分析智能体                               ║
    ║                                                               ║
    ║          关键词搜索 · AI分析 · 专业报告                       ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def run_analysis(keyword, count=50, use_mock=None, use_real_crawl=True, open_browser=False):
    """执行完整分析流程"""
    print_banner()

    if use_mock is None:
        use_mock = config.USE_MOCK

    mode_str = "Mock模式" if use_mock else "API模式 (通义千问)"
    source_str = "新浪新闻" if use_real_crawl else "模拟数据"

    print(f"[配置] 数据源: {source_str}")
    print(f"[配置] 分析模式: {mode_str}")
    print(f"[配置] 关键词: {keyword}")
    print(f"[配置] 数据量: {count}")
    print("=" * 60)

    try:
        # 步骤1: 数据采集
        print("\n[1/6] 正在采集新闻数据...")
        crawler = SinaNewsCrawler()

        if use_real_crawl:
            news_data = crawler.fetch_sina_news(keyword, count)
            if not news_data:
                print("[提示] 真实数据获取失败，使用模拟数据")
                news_data = crawler.get_mock_data(keyword, count)
        else:
            news_data = crawler.get_mock_data(keyword, count)

        print(f"[完成] 获取 {len(news_data)} 条新闻")

        # 步骤2: 数据清洗
        print("\n[2/6] 正在清洗数据...")
        preprocessor = DataPreprocessor()
        preprocessor.load_data(news_data)
        preprocessor.clean_data()
        preprocessor.add_metadata()
        print(f"[完成] 清洗后 {len(preprocessor.df)} 条")

        # 步骤3: AI分析
        print("\n[3/6] 正在进行AI分析...")
        analyzer = AIAnalyzer(use_mock=use_mock)

        def progress(current, total):
            if current % 10 == 0:
                print(f"[进度] AI分析中... {current}/{total}")

        analyzed_df = analyzer.analyze_batch(preprocessor.df, progress_callback=progress)
        print(f"[完成] AI分析完成")

        # 步骤4: 话题分析
        print("\n[4/6] 正在进行话题分析...")
        topic_analyzer = TopicAnalyzer()
        topic_analyzer.load_data(analyzed_df)
        top_keywords = topic_analyzer.extract_keywords(10)
        topic_analyzer.cluster_topics()
        topic_analyzer.assign_topics()
        print(f"[完成] 提取 {len(top_keywords)} 个关键词，{len(topic_analyzer.topics)} 个话题")

        # 步骤5: 聚合统计
        print("\n[5/6] 正在进行聚合分析...")
        aggregator = DataAggregator()
        aggregator.load_data(topic_analyzer.df)
        aggregator.stats['top_keywords'] = top_keywords
        stats = aggregator.get_all_stats()

        trend = stats['trend']
        sentiment_zh = {"positive": "正面", "neutral": "中性", "negative": "负面"}
        print(f"[完成] 情绪: {sentiment_zh.get(trend.get('overall_sentiment'), '中性')}")

        # 步骤6: 生成报告
        print("\n[6/6] 正在生成报告...")

        # 生成报告
        report_generator = ReportGenerator()
        report_generator.set_topic(keyword)
        report_generator.set_stats(stats)
        json_path, txt_path = report_generator.save_reports()

        # 生成图表
        visualizer = DataVisualizer()
        chart_path = visualizer.plot_sentiment_distribution(stats)

        # 生成HTML报告
        html_generator = HTMLReportGenerator()
        html_generator.set_topic(keyword)
        html_generator.set_stats(stats)
        html_path = html_generator.generate_html_report()

        # 打印摘要
        print("\n" + "=" * 60)
        print("🎉 分析完成!")
        print("=" * 60)
        print(f"\n📊 关键词「{keyword}」舆情分析")
        print("-" * 60)
        print(f"  整体情绪: {sentiment_zh.get(trend.get('overall_sentiment'), '中性')}")
        print(f"  风险等级: {trend.get('risk_level', '未知')}")
        print(f"  正面新闻: {trend.get('positive_ratio', 0):.1f}%")
        print(f"  中性新闻: {trend.get('neutral_ratio', 0):.1f}%")
        print(f"  负面新闻: {trend.get('negative_ratio', 0):.1f}%")
        print("-" * 60)
        print(f"\n📁 输出文件:")
        print(f"  📄 JSON报告: {json_path}")
        print(f"  📄 文本报告: {txt_path}")
        print(f"  📄 HTML报告: {html_path}")
        print(f"  📈 图表: {chart_path}")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(
        description="新浪新闻舆情分析智能体",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py --keyword "AI"                    # 分析AI相关舆情
  python main.py -k "房地产" --count 50           # 分析房地产舆情
  python main.py -k "新能源" --real-crawl        # 真实爬取
  python main.py -k "特斯拉" --api               # 使用API分析
        """
    )

    parser.add_argument("--keyword", "-k", type=str, default="AI", help="搜索关键词")
    parser.add_argument("--count", "-n", type=int, default=50, help="数据条数")
    parser.add_argument("--real-crawl", "-r", action="store_true", help="真实爬取新浪新闻")
    parser.add_argument("--mock", "-m", action="store_true", help="使用Mock模式")
    parser.add_argument("--api", action="store_true", help="使用通义千问API")

    args = parser.parse_args()

    use_mock = args.mock if args.mock else not args.api
    use_real = args.real_crawl

    success = run_analysis(
        keyword=args.keyword,
        count=args.count,
        use_mock=use_mock,
        use_real_crawl=use_real
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()