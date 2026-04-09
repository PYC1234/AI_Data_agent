"""
爬虫模块 - 真实数据采集
从微博热搜等公开平台爬取舆情数据
"""

import json
import random
import os
import re
import time
from datetime import datetime, timedelta
import requests
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import RAW_DATA_PATH


class DataCrawler:
    """数据采集器 - 支持真实网络爬取"""

    def __init__(self):
        self.data = []
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Referer": "https://weibo.com/"
        })

    def fetch_weibo_hotsearch(self, count=50):
        """
        爬取微博热搜数据

        Args:
            count: 获取条数

        Returns:
            list: 热搜数据列表
        """
        print("[Crawler] 正在从微博热搜获取数据...")

        try:
            url = "https://weibo.com/ajax/side/hotSearch"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            result = response.json()

            if result.get("ok") != 1:
                raise Exception("API返回状态异常")

            data = result.get("data", {}).get("realtime", [])
            print(f"[Crawler] 获取到 {len(data)} 条微博热搜数据")

            # 转换格式
            hot_data = []
            for i, item in enumerate(data[:count]):
                hot_data.append({
                    "id": i + 1,
                    "text": item.get("word", ""),
                    "source": "微博热搜",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "category": self._categorize_topic(item.get("word", "")),
                    "hot_value": item.get("raw_hot", 0),
                    "label": item.get("label_name", "")
                })

            return hot_data

        except Exception as e:
            print(f"[Crawler] 微博热搜获取失败: {str(e)}")
            return []

    def fetch_zhihu_hot(self, count=30):
        """
        爬取知乎热榜数据

        Args:
            count: 获取条数

        Returns:
            list: 热榜数据列表
        """
        print("[Crawler] 正在从知乎热榜获取数据...")

        try:
            url = "https://www.zhihu.com/api/v4/hot-lists/total"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            result = response.json()

            data = result.get("data", [])
            print(f"[Crawler] 获取到 {len(data)} 条知乎热榜数据")

            hot_data = []
            for i, item in enumerate(data[:count]):
                target = item.get("target", {})
                title = target.get("title", "")
                excerpt = target.get("excerpt", "")[:100]

                hot_data.append({
                    "id": i + 1,
                    "text": title if title else excerpt,
                    "source": "知乎热榜",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "category": self._categorize_topic(title),
                    "vote_count": target.get("voteup_count", 0),
                    "comment_count": target.get("comment_count", 0)
                })

            return hot_data

        except Exception as e:
            print(f"[Crawler] 知乎热榜获取失败: {str(e)}")
            return []

    def fetch_baidu_hot(self, count=50):
        """
        爬取百度热搜数据

        Args:
            count: 获取条数

        Returns:
            list: 热搜数据列表
        """
        print("[Crawler] 正在从百度热搜获取数据...")

        try:
            url = "https://top.baidu.com/api?safesearch=true&pn=0"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            result = response.json()

            data = result.get("data", [])
            print(f"[Crawler] 获取到 {len(data)} 条百度热搜数据")

            hot_data = []
            for i, item in enumerate(data[:count]):
                hot_data.append({
                    "id": i + 1,
                    "text": item.get("query", ""),
                    "source": "百度热搜",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "category": self._categorize_topic(item.get("query", "")),
                    "heat_index": item.get("heatIndex", 0),
                    "desc": item.get("desc", "")[:50]
                })

            return hot_data

        except Exception as e:
            print(f"[Crawler] 百度热搜获取失败: {str(e)}")
            return []

    def fetch_douyin_hot(self, count=30):
        """
        爬取抖音热榜数据

        Args:
            count: 获取条数

        Returns:
            list: 热榜数据列表
        """
        print("[Crawler] 正在从抖音热榜获取数据...")

        try:
            url = "https://www.douyin.com/aweme/v1/web/hot/search/list/?aid=6383"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            result = response.json()

            word_list = result.get("data", {}).get("word_list", [])
            print(f"[Crawler] 获取到 {len(word_list)} 条抖音热榜数据")

            hot_data = []
            for i, item in enumerate(word_list[:count]):
                hot_data.append({
                    "id": i + 1,
                    "text": item.get("word", ""),
                    "source": "抖音热榜",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "category": self._categorize_topic(item.get("word", "")),
                    "hot_value": item.get("hot_value", 0)
                })

            return hot_data

        except Exception as e:
            print(f"[Crawler] 抖音热榜获取失败: {str(e)}")
            return []

    def _categorize_topic(self, topic):
        """
        根据话题内容自动分类

        Args:
            topic: 话题文本

        Returns:
            str: 分类
        """
        topic_lower = topic.lower()

        # 金融相关关键词
        finance_keywords = ["股", "市", "涨", "跌", "基金", "投资", "行情", "大盘", "指数", "A股", "港股", "美股", "ETF", "证券", "银行", "保险", "期货", "比特币", "加密", "黄金", "原油"]
        # 科技相关关键词
        tech_keywords = ["手机", "电脑", "苹果", "华为", "小米", "三星", "OPPO", "vivo", "iPhone", "芯片", "处理器", "AI", "人工智能", "发布会", "系统", "软件", "APP", "应用", "游戏", "元宇宙", "VR", "AR", "智能", "科技", "互联网"]
        # 娱乐相关关键词
        entertainment_keywords = ["明星", "电影", "电视剧", "综艺", "演唱会", "演员", "歌手", "偶像", "塌房", "恋情", "出轨", "离婚", "结婚", "官宣", "热搜", "八卦", "韩流", "好莱坞", "票房", "导演"]
        # 社会相关关键词
        social_keywords = ["疫情", "政策", "教育", "医疗", "就业", "房价", "留学", "移民", "旅游", "天气", "灾害", "事故", "犯罪", "社会", "国际", "外交", "军事", "政治"]

        for kw in finance_keywords:
            if kw in topic:
                return "金融"
        for kw in tech_keywords:
            if kw in topic:
                return "科技"
        for kw in entertainment_keywords:
            if kw in topic:
                return "娱乐"
        for kw in social_keywords:
            if kw in topic:
                return "社会"

        return "综合"

    def fetch_all_platforms(self, count_per_platform=15):
        """
        从多个平台爬取数据

        Args:
            count_per_platform: 每个平台获取的条数

        Returns:
            list: 合并后的数据列表
        """
        all_data = []

        # 依次爬取各平台
        platforms = [
            ("微博热搜", self.fetch_weibo_hotsearch),
            ("知乎热榜", self.fetch_zhihu_hot),
            ("百度热搜", self.fetch_baidu_hot),
            ("抖音热榜", self.fetch_douyin_hot)
        ]

        for platform_name, fetch_func in platforms:
            try:
                data = fetch_func(count_per_platform)
                all_data.extend(data)
                time.sleep(0.5)  # 避免请求过快
            except Exception as e:
                print(f"[Crawler] {platform_name}获取失败: {str(e)}")

        print(f"[Crawler] 共获取 {len(all_data)} 条数据")

        # 按时间排序
        all_data.sort(key=lambda x: x.get("time", ""), reverse=True)

        return all_data

    def save_to_file(self, filepath=None, topic=None, count=50, use_real_data=True):
        """
        保存数据到JSON文件

        Args:
            filepath: 保存路径
            topic: 主题关键词（用于过滤数据）
            count: 获取数据条数
            use_real_data: 是否使用真实数据

        Returns:
            str: 保存的文件路径
        """
        if filepath is None:
            filepath = RAW_DATA_PATH

        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        if use_real_data:
            # 真实数据模式
            all_data = self.fetch_all_platforms(count_per_platform=count // 3 + 5)

            # 如果指定了主题，过滤相关内容
            if topic:
                print(f"[Crawler] 根据主题『{topic}』过滤数据...")
                topic_lower = topic.lower()
                filtered_data = []
                for item in all_data:
                    text_lower = item["text"].lower()
                    # 主题匹配：标题包含关键词或关键词长度>=2的字符在标题中
                    if topic_lower in text_lower:
                        filtered_data.append(item)
                    elif len(topic) >= 2 and any(c in text_lower for c in topic if not c.isdigit()):
                        filtered_data.append(item)

                if filtered_data:
                    all_data = filtered_data
                    print(f"[Crawler] 主题相关数据: {len(all_data)} 条")
                else:
                    print(f"[Crawler] 无主题完全匹配数据，保留原始数据用于分析")

            self.data = all_data[:count]

            if self.data:
                print(f"[Crawler] 真实数据采集完成，共 {len(self.data)} 条")
            else:
                print(f"[Crawler] 真实数据获取失败，切换到模拟数据...")
                self.data = self._generate_mock_for_topic(topic or "热搜话题", count)

        else:
            # 纯模拟数据模式
            self.data = self._generate_mock_for_topic(topic or "热搜话题", count)

        # 保存到文件
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

        print(f"[Crawler] 数据已保存至: {filepath}")

        return filepath

    def _generate_mock_for_topic(self, topic, count=50):
        """
        为主题生成模拟舆情数据

        Args:
            topic: 主题
            count: 条数

        Returns:
            list: 模拟数据
        """
        templates = [
            {"text": f"关于{topic}，大家怎么看？", "source": "微博", "category": "社交"},
            {"text": f"{topic}上了热搜，引发网友热议", "source": "微博", "category": "社交"},
            {"text": f"深度分析{topic}背后的原因", "source": "知乎", "category": "深度"},
            {"text": f"{topic}最新消息汇总", "source": "百度", "category": "资讯"},
            {"text": f"为什么{topic}突然这么火？", "source": "抖音", "category": "短视频"},
            {"text": f"{topic}成为近期最热门话题", "source": "微博", "category": "社交"},
            {"text": f"专业人士对{topic}的解读", "source": "知乎", "category": "深度"},
            {"text": f"{topic}相关数据曝光", "source": "媒体", "category": "资讯"},
            {"text": f"网友对{topic}的评价两极分化", "source": "微博", "category": "社交"},
            {"text": f"{topic}背后的真相揭秘", "source": "抖音", "category": "短视频"},
        ]

        base_time = datetime.now() - timedelta(days=7)
        data = []

        for i in range(count):
            template = random.choice(templates)
            data.append({
                "id": i + 1,
                "text": template["text"],
                "source": template["source"],
                "time": (base_time + timedelta(hours=random.randint(0, 168))).strftime("%Y-%m-%d %H:%M:%S"),
                "category": template["category"]
            })

        return data

    def load_from_file(self, filepath=None):
        """从文件加载数据"""
        if filepath is None:
            filepath = RAW_DATA_PATH

        if not os.path.exists(filepath):
            print(f"[Crawler] 文件不存在: {filepath}")
            return []

        with open(filepath, "r", encoding="utf-8") as f:
            self.data = json.load(f)

        print(f"[Crawler] 已加载 {len(self.data)} 条数据")
        return self.data


def main():
    """模块测试入口"""
    crawler = DataCrawler()

    print("=" * 50)
    print("请选择数据来源模式：")
    print("1. 真实爬取（微博/知乎/百度/抖音热搜）")
    print("2. 模拟数据（指定主题生成）")
    print("=" * 50)

    choice = input("请输入选项 (1/2): ").strip()

    if choice == "1":
        topic = input("请输入关注主题（可选，直接回车跳过）: ").strip()
        if not topic:
            topic = None
        crawler.save_to_file(topic=topic, count=50, use_real_data=True)
    else:
        topic = input("请输入模拟主题: ").strip()
        if not topic:
            topic = "热搜话题"
        crawler.save_to_file(topic=topic, count=50, use_real_data=False)

    print("\n=== 数据样本 ===")
    for item in crawler.data[:5]:
        print(f"[{item['source']}] {item['time']}: {item['text'][:40]}...")


if __name__ == "__main__":
    main()
