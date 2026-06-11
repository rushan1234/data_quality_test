# 快速开始指南

## 1. 环境准备

```bash
# Python 3.7+
pip install pytest pymysql redis kafka-python

# 安装报告插件（可选）
pip install pytest-html
```

## 2. 配置连接信息

编辑 `lib/conf.cfg`：

```ini
[mysql]
host=your_mysql_host
port=3306
user=your_user
password=your_password

[hive]
host=your_hive_host
port=10000

[kafka]
bootstrap_servers=your_kafka:9092

[redis]
redis_ip=your_redis
redis_port=6379
```

## 3. 编写用例

按照以下模板创建测试文件：

```python
# cases/completeness/test_my_table.py
import pytest
from lib.base_test import BaseDataQualityTest

@pytest.mark.completeness
class TestMyTableCompleteness(BaseDataQualityTest):
    TARGET_TABLE = "my_table"
    TARGET_DB = "my_db"

    def test_user_id_not_null(self):
        total = self.mysql.query_count(self.TARGET_TABLE)
        null_count = self.mysql.query_null_count(self.TARGET_TABLE, "user_id")
        self.assert_completeness(total, null_count, self.TARGET_TABLE, "user_id")
```

## 4. 运行测试

```bash
# 按维度运行
pytest cases/completeness/ -v -m completeness

# 按表运行
pytest cases/ -v --target-table=my_table

# 生成 JSON 报告
pytest cases/ -v --report-dir=./report

# 生成 HTML 报告
pytest cases/ -v --html=report.html --self-contained-html

# 一键运行全部
bash start_test_all.sh
```

## 5. 查看报告

报告生成在 `--report-dir` 指定的目录下，格式为 `dq_report_YYYYMMDD_HHMMSS.json`。
