# 数据质量自动化测试框架 (Data Quality Test Framework)

基于 Pytest + 数据驱动的数据质量自动化测试框架，覆盖数据质量六大维度。

## 目录结构

```
data_quality_test/
├── README.md              # 框架说明
├── conftest.py            # 根级 pytest 配置（hooks、fixtures、报告生成）
├── pytest.ini             # pytest 运行配置
├── .gitignore             # Git 忽略规则
├── lib/                   # 公共库模块
│   ├── __init__.py
│   ├── config.py          # 配置解析器（读取 conf.cfg）
│   ├── conf.cfg           # 配置文件（数据库/SLA/报表等）
│   ├── base_test.py       # 测试基类（BaseDataQualityTest）
│   ├── data_validator.py  # 数据质量校验引擎（六大维度）
│   ├── mysqlHelper.py     # MySQL 操作封装
│   ├── hiveHelper.py      # Hive/Spark 操作封装
│   ├── kafkaHelper.py     # Kafka 操作封装
│   ├── redisHelper.py     # Redis 操作封装
│   └── logger.py          # 日志模块
├── cases/                 # 测试用例目录（按维度组织）
│   ├── __init__.py
│   ├── accuracy/          # 准确性
│   ├── completeness/      # 完整性
│   ├── consistency/       # 一致性
│   ├── timeliness/        # 及时性
│   ├── uniqueness/        # 唯一性
│   └── compliance/        # 合规性
├── data/                  # 测试数据文件
│   ├── conf/              # 数据质量规则配置
│   └── samples/           # 采样数据
├── docs/                  # 文档
├── tools/                 # 运维工具
│   ├── shell/             # Shell 脚本
│   ├── monitor/           # 监控脚本
│   └── report/            # 报告脚本
├── utils/                 # 工具函数
├── logs/                  # 日志目录
├── start_test_all.sh      # 一键执行所有测试
└── retry_failed_cases.sh  # 重跑失败用例
```

## 六大数据质量维度

| 维度 | 英文 | Marker | 说明 |
|------|------|--------|------|
| 准确性 | Accuracy | `@pytest.mark.accuracy` | 数据值是否与真实情况一致 |
| 完整性 | Completeness | `@pytest.mark.completeness` | 数据是否缺失、空值率 |
| 一致性 | Consistency | `@pytest.mark.consistency` | 跨表/跨系统数据是否一致 |
| 及时性 | Timeliness | `@pytest.mark.timeliness` | 数据产出是否在 SLA 内 |
| 唯一性 | Uniqueness | `@pytest.mark.uniqueness` | 主键/关键字段是否唯一 |
| 合规性 | Compliance | `@pytest.mark.compliance` | 脱敏、敏感数据合规 |

## 快速开始

### 1. 配置数据库连接

编辑 `lib/conf.cfg`，填写目标数据库连接信息。

### 2. 编写测试用例

```python
# cases/completeness/test_completeness.py
import pytest
from lib.base_test import BaseDataQualityTest

@pytest.mark.completeness
class TestUserTableCompleteness(BaseDataQualityTest):
    TARGET_TABLE = "user_table"
    TARGET_DB = "analytics"

    def test_user_id_not_null(self):
        total = self.mysql.query_count(self.TARGET_TABLE)
        null_count = self.mysql.query_null_count(self.TARGET_TABLE, "user_id")
        self.assert_completeness(total, null_count, self.TARGET_TABLE, "user_id")

    def test_row_count_valid(self):
        count = self.mysql.query_count(self.TARGET_TABLE)
        self.assert_row_count(count, expected_min=1000, table=self.TARGET_TABLE)
```

### 3. 运行测试

```bash
# 运行所有测试
bash start_test_all.sh

# 按维度运行
pytest cases/completeness/ -v -m completeness

# 按表名运行
pytest cases/ -v --target-table=user_table --target-db=analytics

# 生成 HTML 报告
pytest cases/ --html=report.html --self-contained-html
```

## 框架设计特点

- **Pytest 驱动**：复用 pytest 生态（参数化、fixture、marker、插件）
- **数据驱动**：通过 `--target-table`/`--target-db` 等 CLI 参数驱动测试
- **维度分类**：六大维度独立目录，通过 marker 灵活筛选
- **可扩展**：BaseDataQualityTest 提供统一基类，新增维度只需继承
- **报告集成**：Session 级自动生成 JSON 格式数据质量报告
