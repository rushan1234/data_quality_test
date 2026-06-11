# 数据质量测试框架架构设计

## 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    pytest 执行引擎                        │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │ conftest.py │  │  pytest.ini  │  │   CLI args    │  │
│  │ (hooks/fix) │  │  (config)    │  │ --target-*    │  │
│  └─────────────┘  └──────────────┘  └───────────────┘  │
├─────────────────────────────────────────────────────────┤
│                    测试用例层 (cases/)                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │accuracy  │ │completen │ │consisten │ │timelines │   │
│  │ 准确性   │ │ 完整性   │ │ 一致性   │ │ 及时性   │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘   │
│  ┌──────────┐ ┌──────────┐                              │
│  │uniquenes │ │complianc │                              │
│  │ 唯一性   │ │ 合规性   │                              │
│  └──────────┘ └──────────┘                              │
├─────────────────────────────────────────────────────────┤
│                    公共库层 (lib/)                        │
│  ┌─────────┐ ┌──────────┐ ┌───────────┐ ┌──────────┐  │
│  │config   │ │validator │ │base_test  │ │logger    │  │
│  │配置管理 │ │校验引擎  │ │测试基类   │ │日志      │  │
│  └─────────┘ └──────────┘ └───────────┘ └──────────┘  │
│  ┌─────────┐ ┌──────────┐ ┌───────────┐ ┌──────────┐  │
│  │mysql    │ │hive      │ │kafka      │ │redis     │  │
│  │Helper   │ │Helper    │ │Helper     │ │Helper    │  │
│  └─────────┘ └──────────┘ └───────────┘ └──────────┘  │
├─────────────────────────────────────────────────────────┤
│                    数据层 (data/)                         │
│  ┌──────────────────┐  ┌─────────────────────┐          │
│  │ quality_rules.json│  │ sla_config.json    │          │
│  │ 质量规则配置      │  │ SLA 配置           │          │
│  └──────────────────┘  └─────────────────────┘          │
└─────────────────────────────────────────────────────────┘
```

## 核心组件

### 1. BaseDataQualityTest (lib/base_test.py)

测试基类，继承自 object（无框架依赖）。提供：

- `setup_class` / `teardown_class`：类级别资源初始化和报告输出
- 便捷断言方法：`assert_completeness`、`assert_accuracy`、`assert_consistency` 等

### 2. DataValidator (lib/data_validator.py)

校验引擎核心，六大维度方法：

| 维度 | 方法 | 说明 |
|------|------|------|
| completeness | `check_completeness` | 空值率检查 |
| completeness | `check_row_count` | 行数检查 |
| completeness | `check_required_columns` | 必填列检查 |
| accuracy | `check_value_range` | 值范围检查 |
| accuracy | `check_exact_match` | 精确匹配 |
| accuracy | `check_aggregate_match` | 聚合值匹配 |
| accuracy | `check_regex` | 正则匹配 |
| consistency | `check_cross_table_count` | 跨表行数 |
| consistency | `check_cross_table_aggregate` | 跨表聚合 |
| consistency | `check_referential_integrity` | 引用完整性 |
| timeliness | `check_data_freshness` | 数据新鲜度 |
| timeliness | `check_etl_completion` | ETL 完成状态 |
| uniqueness | `check_unique` | 唯一性检查 |
| uniqueness | `check_primary_key` | 主键唯一 |
| compliance | `check_pii_masking` | PII 脱敏 |
| compliance | `check_sensitive_data` | 敏感数据泄露 |

### 3. Config (lib/config.py)

从 `conf.cfg` 读取配置，支持属性访问。

## 测试执行流程

```
1. pytest 启动
2. conftest.py pytest_configure: 注册 markers
3. conftest.py pytest_collection_modifyitems: 根据目录自动打 marker
4. 测试用例 setup_class: 初始化 MySQLHelper、DataValidator 等
5. 每个 test_* 方法执行: 调用 validator 方法 → 断言
6. 测试用例 teardown_class: 输出维度报告
7. conftest.py pytest_sessionfinish: 生成最终 JSON 报告
```
