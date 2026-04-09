"""
数据预处理模块 - 数据清洗与结构化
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
        """加载原始数据"""
        self.df = pd.DataFrame(data)
        print(f"[Preprocess] 原始数据: {len(self.df)} 条")
        return self.df

    def clean_data(self):
        """执行数据清洗"""
        if self.df is None:
            raise ValueError("请先调用 load_data 加载数据")

        initial_count = len(self.df)

        self.df = self._remove_nulls()
        self.df = self._remove_duplicates()
        self.df = self._clean_text()
        self.df = self._normalize_text()

        final_count = len(self.df)
        print(f"[Preprocess] 清洗完成: {initial_count} -> {final_count} 条")

        return self.df

    def _remove_nulls(self):
        """去除空值"""
        self.df = self.df.dropna(subset=["text"])
        self.df = self.df[self.df["text"].str.strip() != ""]
        return self.df.reset_index(drop=True)

    def _remove_duplicates(self):
        """去除重复"""
        before = len(self.df)
        self.df = self.df.drop_duplicates(subset=["text"], keep="first")
        if before != len(self.df):
            print(f"[Preprocess] 去除重复: {before} -> {len(self.df)}")
        return self.df.reset_index(drop=True)

    def _clean_text(self):
        """清洗文本"""
        def clean_single_text(text):
            if not isinstance(text, str):
                return ""
            text = re.sub(r'http[s]?://\S+', '', text)
            text = re.sub(r'@\w+', '', text)
            text = re.sub(r'#\w+#', '', text)
            text = re.sub(r'\s+', ' ', text)
            return text.strip()

        self.df["text_clean"] = self.df["text"].apply(clean_single_text)
        self.df = self.df[self.df["text_clean"] != ""]
        return self.df.reset_index(drop=True)

    def _normalize_text(self):
        """文本标准化"""
        def normalize_single_text(text):
            rstring = ""
            for char in text:
                inside_code = ord(char)
                if inside_code == 12288:
                    inside_code = 32
                elif 65281 <= inside_code <= 65374:
                    inside_code -= 65248
                rstring += chr(inside_code)
            return rstring.replace('\r\n', '\n').replace('\r', '\n')

        self.df["text_clean"] = self.df["text_clean"].apply(normalize_single_text)
        return self.df

    def add_metadata(self):
        """添加元数据"""
        self.df["text_length"] = self.df["text_clean"].str.len()
        return self.df

    def save_to_csv(self, filepath=None):
        """保存到CSV"""
        if filepath is None:
            filepath = PROCESSED_DATA_PATH
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.df.to_csv(filepath, index=False, encoding="utf-8-sig")
        print(f"[Preprocess] 清洗后数据已保存至: {filepath}")
        return filepath

    def get_statistics(self):
        """获取统计信息"""
        return {
            "total_count": len(self.df),
            "category_distribution": self.df["category"].value_counts().to_dict(),
            "source_distribution": self.df["source"].value_counts().to_dict(),
            "avg_text_length": self.df["text_length"].mean(),
        }


def main():
    from crawler import DataCrawler
    crawler = DataCrawler()
    raw_data = crawler.generate_mock_data(50)
    preprocessor = DataPreprocessor()
    preprocessor.load_data(raw_data)
    preprocessor.clean_data()
    preprocessor.add_metadata()
    preprocessor.save_to_csv()
    print("\n=== 数据统计 ===")
    print(f"总条数: {preprocessor.get_statistics()['total_count']}")

if __name__ == "__main__":
    main()
