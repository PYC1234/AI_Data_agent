"""
话题分析模块 - 关键词提取与话题聚类
"""

import pandas as pd
from collections import Counter
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TopicAnalyzer:
    """话题分析器"""

    def __init__(self):
        self.df = None
        self.topics = []
        self.topic_keywords = {}

    def load_data(self, df):
        """加载数据"""
        self.df = df
        return self

    def extract_keywords(self, top_n=20):
        """
        提取高频关键词

        Returns:
            list: 关键词列表 [{"keyword": str, "count": int}]
        """
        all_keywords = []

        # 从AI分析结果获取
        if 'ai_keywords' in self.df.columns:
            for kws in self.df['ai_keywords']:
                if isinstance(kws, list):
                    all_keywords.extend(kws)

        # 从原始关键词获取
        if 'keywords' in self.df.columns:
            for kws in self.df['keywords']:
                if isinstance(kws, list):
                    all_keywords.extend(kws)

        # 从标题和内容提取
        for _, row in self.df.iterrows():
            text = str(row.get('title_clean', '')) + ' ' + str(row.get('content_clean', ''))
            # 提取2-4字词组
            words = re.findall(r'[\u4e00-\u9fff]{2,4}', text)
            all_keywords.extend(words)

        # 过滤停用词
        stopwords = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '什么', '怎么', '为什么'}
        all_keywords = [kw for kw in all_keywords if kw not in stopwords and len(kw) >= 2]

        counter = Counter(all_keywords)
        top_keywords = counter.most_common(top_n)

        return [{"keyword": kw, "count": cnt} for kw, cnt in top_keywords]

    def cluster_topics(self, top_n=5):
        """
        聚类出N个主要话题

        Returns:
            list: 话题列表 [{"topic": str, "keywords": [], "count": int}]
        """
        keywords = self.extract_keywords(top_n=50)

        # 简单的话题分组
        topic_groups = {
            "市场趋势": ["市场", "行业", "规模", "增长", "扩大", "下滑", "趋势"],
            "政策监管": ["政策", "监管", "规定", "标准", "规范", "整治"],
            "技术创新": ["技术", "创新", "研发", "突破", "智能", "数字化"],
            "企业动态": ["企业", "公司", "业绩", "合作", "战略", "布局"],
            "投资融资": ["投资", "融资", "上市", "估值", "资本", "基金"],
            "风险挑战": ["风险", "挑战", "问题", "困难", "压力", "亏损"],
            "国际合作": ["国际", "全球", "海外", "出口", "进口", "合作"],
            "消费者": ["用户", "消费者", "需求", "市场", "体验", "服务"]
        }

        topics = []
        used_keywords = set()

        for group_name, group_kws in topic_groups.items():
            matched = []
            for kw_item in keywords:
                kw = kw_item['keyword']
                if any(gk in kw for gk in group_kws) and kw not in used_keywords:
                    matched.append(kw)
                    used_keywords.add(kw)

            if matched:
                topics.append({
                    "topic": group_name,
                    "keywords": matched[:5],
                    "count": len(matched)
                })

        # 按数量排序
        topics.sort(key=lambda x: x['count'], reverse=True)

        self.topics = topics[:top_n]

        # 构建话题关键词映射
        self.topic_keywords = {t['topic']: t['keywords'] for t in self.topics}

        return self.topics

    def assign_topics(self):
        """
        为每条新闻分配话题

        Returns:
            DataFrame: 添加了topic列的DataFrame
        """
        if not self.topics:
            self.cluster_topics()

        def find_topic(row):
            text = str(row.get('title_clean', '')) + ' ' + str(row.get('content_clean', ''))

            for topic, keywords in self.topic_keywords.items():
                if any(kw in text for kw in keywords):
                    return topic

            return "其他"

        self.df['topic'] = self.df.apply(find_topic, axis=1)

        return self.df

    def get_topic_distribution(self):
        """获取话题分布"""
        if 'topic' not in self.df.columns:
            self.assign_topics()

        return self.df['topic'].value_counts().to_dict()


def main():
    from crawler import SinaNewsCrawler
    from preprocess import DataPreprocessor

    crawler = SinaNewsCrawler()
    data = crawler.get_mock_data("AI", count=30)

    preprocessor = DataPreprocessor()
    preprocessor.load_data(data)
    preprocessor.clean_data()

    analyzer = TopicAnalyzer()
    analyzer.load_data(preprocessor.df)

    keywords = analyzer.extract_keywords(20)
    print("=== 关键词 Top 10 ===")
    for kw in keywords[:10]:
        print(f"  {kw['keyword']}: {kw['count']}")

    topics = analyzer.cluster_topics(5)
    print("\n=== 话题聚类 ===")
    for t in topics:
        print(f"  {t['topic']}: {t['keywords']}")


if __name__ == "__main__":
    main()