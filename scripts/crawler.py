"""
爬虫模块 - 微博热搜舆情数据采集
"""

import json
import random
import os
from datetime import datetime, timedelta
import requests
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import RAW_DATA_PATH


class DataCrawler:
    """数据采集器 - 微博热搜舆情"""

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
        """爬取微博热搜数据"""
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

            hot_data = []
            for i, item in enumerate(data[:count]):
                hot_data.append({
                    "id": i + 1,
                    "text": item.get("word", ""),
                    "source": "微博热搜",
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "category": self._categorize(item.get("word", "")),
                    "hot_value": item.get("raw_hot", 0),
                    "label": item.get("label_name", "")
                })

            return hot_data

        except Exception as e:
            print(f"[Crawler] 微博热搜获取失败: {str(e)}")
            return []

    def _categorize(self, topic):
        """话题分类"""
        topic_lower = topic.lower()

        entertainment = ["演唱会", "电影", "电视剧", "综艺", "明星", "演员", "歌手", "偶像", "恋情", "结婚", "出轨", "官宣", "热搜", "八卦", "韩流", "票房", "导演", "综艺", "舞台", "新歌", "MV", "生日", "塌房"]
        social = ["政策", "教育", "医疗", "就业", "房价", "留学", "旅游", "天气", "灾害", "事故", "犯罪", "社会", "国际", "外交", "军事", "疫情", "防疫", "疫苗", "核酸"]
        tech = ["手机", "电脑", "苹果", "华为", "小米", "三星", "芯片", "AI", "发布会", "系统", "APP", "应用", "游戏", "智能", "科技", "互联网", "数码", "折叠屏", "5G", "6G", "自动驾驶"]
        life = ["美食", "餐厅", "旅游", "酒店", "航空", "健身", "护肤", "美妆", "穿搭", "购物", "超市", "奶茶", "咖啡", "零食", "宠物", "养猫", "养狗", "家居", "装修"]

        for kw in entertainment:
            if kw in topic:
                return "娱乐"
        for kw in social:
            if kw in topic:
                return "社会"
        for kw in tech:
            if kw in topic:
                return "科技"
        for kw in life:
            if kw in topic:
                return "生活"

        return "综合"

    def _generate_mock_for_topic(self, topic, count=50):
        """为主题生成模拟舆情数据"""
        templates = [
            {"text": f"关于{topic}，大家怎么看？", "source": "微博热搜", "category": "综合"},
            {"text": f"{topic}上了热搜，引发网友热议", "source": "微博热搜", "category": "综合"},
            {"text": f"深度分析{topic}背后的原因", "source": "微博热搜", "category": "综合"},
            {"text": f"{topic}最新消息汇总", "source": "微博热搜", "category": "综合"},
            {"text": f"为什么{topic}突然这么火？", "source": "微博热搜", "category": "综合"},
            {"text": f"{topic}成为近期最热门话题", "source": "微博热搜", "category": "综合"},
            {"text": f"网友对{topic}的评价两极分化", "source": "微博热搜", "category": "综合"},
            {"text": f"{topic}背后的真相揭秘", "source": "微博热搜", "category": "综合"},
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

    def save_to_file(self, filepath=None, topic=None, count=50, use_real_data=True):
        """保存数据"""
        if filepath is None:
            filepath = RAW_DATA_PATH

        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        if use_real_data:
            # 只爬微博热搜
            all_data = self.fetch_weibo_hotsearch(count)

            if all_data:
                self.data = all_data[:count]
                print(f"[Crawler] 微博热搜采集完成，共 {len(self.data)} 条")
            else:
                print(f"[Crawler] 微博热搜获取失败，切换到模拟数据...")
                self.data = self._generate_mock_for_topic(topic or "热搜话题", count)
        else:
            self.data = self._generate_mock_for_topic(topic or "热搜话题", count)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

        print(f"[Crawler] 数据已保存至: {filepath}")
        return filepath

    def load_from_file(self, filepath=None):
        """从文件加载数据"""
        if filepath is None:
            filepath = RAW_DATA_PATH

        if not os.path.exists(filepath):
            return []

        with open(filepath, "r", encoding="utf-8") as f:
            self.data = json.load(f)

        print(f"[Crawler] 已加载 {len(self.data)} 条数据")
        return self.data


def main():
    """测试"""
    crawler = DataCrawler()
    crawler.save_to_file(topic="热搜", count=50, use_real_data=True)

    print("\n=== 数据样本 ===")
    for item in crawler.data[:10]:
        print(f"[{item['category']}] {item['text'][:40]}...")


if __name__ == "__main__":
    main()
