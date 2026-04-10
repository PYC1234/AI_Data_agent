"""
数据预处理模块
"""

import pandas as pd
import re
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import PROCESSED_DATA_PATH


class DataPreprocessor:
    """数据预处理器"""

    def __init__(self):
        self.df = None

    def load_data(self, data):
        """加载数据"""
        self.df = pd.DataFrame(data)
        print(f"[Preprocess] 原始数据: {len(self.df)} 条")
        return self.df

    def clean_data(self):
        """清洗数据"""
        if self.df is None:
            raise ValueError("请先加载数据")

        initial = len(self.df)

        # 去除空值
        self.df = self.df.dropna(subset=['title'])
        self.df = self.df[self.df['title'].str.strip() != '']

        # 去除重复
        self.df = self.df.drop_duplicates(subset=['title'], keep='first')

        # 清洗文本
        self.df['title_clean'] = self.df['title'].apply(self._clean_text)
        self.df['content_clean'] = self.df['content'].apply(self._clean_text)

        # 合并标题和内容用于分析
        self.df['text_for_analysis'] = self.df['title_clean'] + ' ' + self.df['content_clean'].str[:200]

        # 添加元数据
        self.df['text_length'] = self.df['text_for_analysis'].str.len()

        final = len(self.df)
        print(f"[Preprocess] 清洗完成: {initial} -> {final} 条")

        return self.df

    def _clean_text(self, text):
        """清洗文本"""
        if not isinstance(text, str):
            return ""

        # 去除HTML标签
        text = re.sub(r'<[^>]+>', '', text)
        # 去除URL
        text = re.sub(r'http[s]?://\S+', '', text)
        # 去除多余空白
        text = re.sub(r'\s+', ' ', text)
        # 去除特殊字符但保留中文
        text = re.sub(r'[^\w\s\u4e00-\u9fff，。、！？；：""''（）]', '', text)

        return text.strip()

    def add_metadata(self):
        """添加元数据"""
        # 提取小时
        def extract_hour(time_str):
            try:
                if ':' in str(time_str):
                    return int(str(time_str).split(':')[0].split()[-1])
                return 0
            except:
                return 0

        self.df['hour'] = self.df['time'].apply(extract_hour)

        return self.df

    def save_to_csv(self, filepath=None):
        """保存清洗后数据"""
        if filepath is None:
            filepath = PROCESSED_DATA_PATH

        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.df.to_csv(filepath, index=False, encoding='utf-8-sig')
        print(f"[Preprocess] 清洗后数据已保存: {filepath}")

        return filepath

    def get_statistics(self):
        """获取统计信息"""
        return {
            "total": len(self.df),
            "source_distribution": self.df['source'].value_counts().head(10).to_dict(),
            "avg_length": self.df['text_length'].mean(),
            "time_range": {
                "earliest": self.df['time'].min(),
                "latest": self.df['time'].max()
            }
        }


def main():
    from crawler import SinaNewsCrawler

    crawler = SinaNewsCrawler()
    data = crawler.get_mock_data("AI", count=20)

    preprocessor = DataPreprocessor()
    preprocessor.load_data(data)
    preprocessor.clean_data()
    preprocessor.add_metadata()
    preprocessor.save_to_csv()

    print("\n=== 统计信息 ===")
    stats = preprocessor.get_statistics()
    for k, v in stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()