# AI Data Agent - 舆情分析智能体

自动化舆情数据分析系统，支持真实数据爬取 + AI智能分析 + HTML报告生成。

## 功能特性

- **真实数据爬取**：微博热搜、抖音热榜实时数据
- **AI智能分析**：情绪分析、关键词提取、趋势判断
- **可视化报告**：自动生成美观的HTML报告，浏览器直接打开
- **多模式支持**：Mock模式（离线可用）/ API模式（通义千问）

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行分析

```bash
# 真实爬取 + Mock分析（推荐）
python main.py --topic "梅西" --real-crawl

# 指定数据量
python main.py --topic "茅台" --count 100 --real-crawl

# 模拟数据模式（离线可用）
python main.py --topic "苹果" --count 50

# 使用通义千问API（需配置config.py）
python main.py --topic "特斯拉" --api
```

## 命令行参数

| 参数 | 说明 |
|------|------|
| `--topic` | 舆情分析主题 |
| `--count` | 数据条数（默认50） |
| `--real-crawl` | 启用真实数据爬取 |
| `--api` | 使用通义千问API模式 |
| `--mock` | 使用Mock模式 |
| `--no-browser` | 不自动打开浏览器 |

## 项目结构

```
AI_Data_agent/
├── main.py              # 主程序入口
├── config.py           # 配置文件
├── requirements.txt     # 依赖清单
├── scripts/
│   ├── crawler.py      # 数据爬取模块
│   ├── preprocess.py   # 数据清洗模块
│   ├── ai_analyzer.py  # AI分析模块
│   ├── aggregator.py   # 聚合统计模块
│   └── html_generator.py # HTML报告生成
├── data/               # 原始数据
├── processed/          # 清洗后数据
└── output/             # 报告输出
```

## 工作流程

```
数据爬取 → 数据清洗 → AI分析 → 聚合统计 → HTML报告
   ↓          ↓          ↓          ↓           ↓
微博/抖音   去重/标准化   情绪/关键词   趋势判断    浏览器打开
```

## 输出示例

分析完成后自动打开HTML报告，包含：
- 核心结论（整体情绪偏向）
- 情绪分布饼图
- 高频关键词云
- 风险提示
- 建议措施

## 技术栈

- Python 3.x
- Pandas / NumPy
- Requests
- Matplotlib
- 通义千问 API（可选）

## License

MIT
