"""
新浪新闻爬虫模块
使用新浪新闻JSON API抓取新闻数据
"""

import re
import json
import os
import time
from datetime import datetime
import requests
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import MAX_NEWS_COUNT, REQUEST_TIMEOUT


class SinaNewsCrawler:
    """新浪新闻爬虫 - 使用官方JSON API"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15",
            "Referer": "https://news.sina.com.cn/"
        })
        self.data = []

    def fetch_sina_news(self, keyword, count=50):
        """
        抓取新浪新闻

        Args:
            keyword: 搜索关键词
            count: 目标条数

        Returns:
            list: 新闻数据列表
        """
        print(f"[Crawler] 正在搜索新浪新闻: {keyword}")

        all_news = []
        page = 1
        page_size = 20

        while len(all_news) < count and page <= 10:
            try:
                # 使用新浪新闻JSON API
                url = "https://feed.mix.sina.com.cn/api/roll/get"
                params = {
                    "pageid": "153",
                    "lid": "2516",
                    "k": keyword,
                    "num": page_size,
                    "page": page
                }

                response = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
                response.raise_for_status()

                result = response.json().get("result", {})

                # API返回 status.code = 0 表示成功
                status_code = result.get("status", {}).get("code", -1)
                if status_code != 0:
                    print(f"[Crawler] 第{page}页API返回错误: code={status_code}")
                    break

                items = result.get("data", [])
                if not items:
                    print(f"[Crawler] 第{page}页无数据")
                    break

                for item in items:
                    news = {
                        "id": len(all_news) + 1,
                        "title": item.get("title", ""),
                        "content": item.get("intro", item.get("title", "")),
                        "source": item.get("media_name", "新浪新闻"),
                        "time": self._parse_time(item.get("ctime", "")),
                        "url": item.get("url", ""),
                        "keywords": [keyword]
                    }

                    if news["title"] and len(news["title"]) > 5:
                        all_news.append(news)

                print(f"[Crawler] 第{page}页获取 {len(items)} 条")
                page += 1
                time.sleep(0.3)

            except requests.exceptions.Timeout:
                print(f"[Crawler] 第{page}页请求超时")
                break
            except Exception as e:
                print(f"[Crawler] 第{page}页错误: {str(e)}")
                continue

        self.data = all_news[:count]
        print(f"[Crawler] 共获取 {len(self.data)} 条新闻")

        if self.data:
            self._save_raw_data()

        return self.data

    def _parse_time(self, ctime):
        """解析时间戳"""
        if not ctime:
            return datetime.now().strftime("%Y-%m-%d %H:%M")

        try:
            # ctime 可能是时间戳或日期字符串
            if str(ctime).isdigit():
                dt = datetime.fromtimestamp(int(ctime))
                return dt.strftime("%Y-%m-%d %H:%M")
            else:
                return str(ctime)[:16]
        except:
            return datetime.now().strftime("%Y-%m-%d %H:%M")

    def _save_raw_data(self, filepath=None):
        """保存原始数据"""
        if filepath is None:
            filepath = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data/raw_data.json")

        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

        print(f"[Crawler] 原始数据已保存: {filepath}")

    def get_mock_data(self, keyword, count=50):
        """生成模拟新闻数据（用于测试或API不可用时）"""
        print(f"[Crawler] 生成模拟新闻数据: {keyword}")

        templates = [
            {"title": f"{keyword}市场迎来新一轮发展机遇", "content": f"随着政策利好出台，{keyword}相关产业链迎来快速发展期。专家表示，{keyword}将成为未来经济增长的重要引擎。", "source": "新浪财经"},
            {"title": f"{keyword}行业分析报告发布", "content": f"最新报告显示，{keyword}市场规模持续扩大，头部企业竞争优势明显。", "source": "新浪财经"},
            {"title": f"投资者关注{keyword}板块", "content": f"近期{keyword}受到资本市场关注，多家机构发布研报看好其发展前景。", "source": "新浪证券"},
            {"title": f"{keyword}技术创新取得突破", "content": f"国内{keyword}企业在技术研发方面取得重大突破，核心竞争力显著提升。", "source": "新浪科技"},
            {"title": f"{keyword}市场面临新挑战", "content": f"尽管{keyword}行业发展迅速，但也面临市场竞争加剧、成本上升等挑战。", "source": "新浪财经"},
            {"title": f"专家解读{keyword}发展趋势", "content": f"业内人士分析认为，{keyword}将进入深度调整期，优胜劣汰将更加明显。", "source": "新浪财经"},
            {"title": f"{keyword}上市公司业绩分化", "content": f"数据显示，{keyword}板块内企业业绩分化明显，头部企业表现优于行业平均水平。", "source": "新浪证券"},
            {"title": f"{keyword}政策环境生变", "content": f"监管政策调整对{keyword}行业产生影响，业内正在评估相关影响。", "source": "新浪财经"},
            {"title": f"{keyword}需求持续增长", "content": f"市场调研显示，{keyword}的市场需求保持稳定增长态势。", "source": "新浪财经"},
            {"title": f"机构看好{keyword}长期价值", "content": f"多家投资机构发布报告，表示看好{keyword}的长期投资价值。", "source": "新浪证券"},
        ]

        import random
        base_time = datetime.now()

        for i, template in enumerate(templates * 5):
            self.data.append({
                "id": i + 1,
                "title": template["title"],
                "content": template["content"],
                "source": template["source"],
                "time": (base_time.replace(hour=random.randint(0, 23), minute=random.randint(0, 59))).strftime('%Y-%m-%d %H:%M'),
                "url": "",
                "keywords": [keyword]
            })

        self.data = self.data[:count]
        print(f"[Crawler] 生成 {len(self.data)} 条模拟数据")
        self._save_raw_data()

        return self.data


def main():
    """测试"""
    keyword = input("请输入搜索关键词: ").strip()
    if not keyword:
        keyword = "AI"

    crawler = SinaNewsCrawler()
    news = crawler.fetch_sina_news(keyword, count=30)

    if not news:
        print("[Crawler] 真实数据获取失败，使用模拟数据")
        news = crawler.get_mock_data(keyword, count=30)

    print("\n=== 数据样本 ===")
    for item in news[:5]:
        print(f"[{item['source']}] {item['time']}: {item['title'][:40]}...")


if __name__ == "__main__":
    main()