# Sina News Opinion Analysis Agent

基于新浪新闻的AI舆情分析系统，自动抓取新闻数据并进行智能分析。

## 项目简介

本系统模拟真实舆情分析师工作流，通过输入关键词，自动完成：
- 新浪新闻数据采集
- 数据清洗与结构化
- AI情绪分析
- 话题聚类分析
- 专业报告生成

## 数据源说明

**新浪新闻搜索** (https://search.sina.com.cn)

- 无需登录，直接可访问
- 支持关键词搜索
- 新闻来源广泛，涵盖财经、科技、社会等多领域
- 数据真实可靠

## 分析框架

报告包含6大模块：

| 模块 | 内容 |
|------|------|
| 数据概览 | 数据量、时间分布、来源统计 |
| 情绪分析 | 正面/中性/负面占比 |
| 话题拆解 | 关键词提取 + 5大话题聚类 |
| 核心观点 | 媒体/专家关注点 |
| 风险与机会 | 负面风险提示 + 潜在机会 |
| 结论与建议 | 总结 + 行动建议 |

## 技术栈

- Python 3.x
- **requests** - HTTP请求
- **BeautifulSoup** - HTML解析
- **pandas** - 数据处理
- **matplotlib** - 数据可视化
- 通义千问 API (可选)

## 项目结构

```
AI_Data_agent/
├── main.py                 # 主程序入口
├── config.py              # 配置文件
├── requirements.txt      # 依赖清单
├── README.md
├── scripts/
│   ├── crawler.py         # 新浪新闻爬虫
│   ├── preprocess.py      # 数据清洗
│   ├── ai_analyzer.py    # AI情绪分析
│   ├── topic_analyzer.py # 话题聚类
│   ├── aggregator.py      # 聚合统计
│   ├── report_generator.py # 报告生成
│   └── visualization.py   # 可视化
├── data/                  # 原始数据
├── processed/             # 清洗后数据
└── output/               # 输出报告
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行分析

```bash
# 分析AI相关舆情（Mock模式）
python main.py --keyword "AI"

# 真实爬取新浪新闻
python main.py --keyword "房地产" --real-crawl

# 使用通义千问API分析
python main.py --keyword "新能源" --api

# 指定数据量
python main.py -k "特斯拉" -n 100
```

### 3. 查看报告

报告保存在 `output/` 目录：
- `report.json` - 结构化JSON报告
- `report.txt` - 专业文本报告
- `chart.png` - 可视化图表

## 命令行参数

| 参数 | 说明 |
|------|------|
| `--keyword`, `-k` | 搜索关键词 |
| `--count`, `-n` | 数据条数（默认50） |
| `--real-crawl`, `-r` | 真实爬取新浪新闻 |
| `--mock`, `-m` | 使用Mock模式 |
| `--api` | 使用通义千问API |

## 项目亮点

- **无需登录** - 直接爬取新浪新闻，无需Cookie或认证
- **AI自动化** - 基于大模型的智能情绪分析和话题提取
- **数据驱动** - 多维度统计分析，专业报告输出
- **模块解耦** - 爬虫、分析、报告分离，便于维护和扩展
- **工程级代码** - 完整的异常处理、日志输出、错误恢复

## 示例输出

```
🎉 分析完成!

📊 关键词「AI」舆情分析
------------------------------------------------------------
  整体情绪: 中性
  风险等级: 低风险
  正面新闻: 35.2%
  中性新闻: 52.1%
  负面新闻: 12.7%
------------------------------------------------------------

📁 输出文件:
  📄 JSON报告: output/report.json
  📄 文本报告: output/report.txt
  📈 图表: output/chart.png
```

## License

MIT