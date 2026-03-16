# ASPICE + MISRA 核心追溯矩阵（PoC）

- 版本：v0.1
- 日期：2026-03-17
- 覆盖策略：核心矩阵优先（SWE.3/SWE.4/SWE.5）

## 1. 追溯表（核心）

| 指标 | ASPICE 条目 | MISRA 分类 | 证据路径 | 说明 |
|---|---|---|---|---|
| `avg_cyclomatic_complexity` | SWE.4.BP4 | Advisory | `quality_metrics.avg_cyclomatic_complexity` | 控制模块结构复杂度 |
| `max_cyclomatic_complexity` | SWE.4.BP4 | Advisory | `quality_metrics.max_cyclomatic_complexity` | 发现局部复杂度热点 |
| `max_function_length` | SWE.3.BP3 | Advisory | `quality_metrics.max_function_length` | 约束函数粒度，利于评审 |
| `duplication_ratio` | SWE.4.BP3 | Required | `quality_metrics.duplication_ratio` | 降低重复逻辑与缺陷复发 |
| `goto_count` | SWE.4.BP5 | Required | `quality_metrics.goto_count` | 约束控制流风险 |
| `global_variable_count` | SWE.4.BP5 | Required | `quality_metrics.global_variable_count` | 控制全局状态耦合 |
| `recursive_function_count` | SWE.5.BP1 | Required | `quality_metrics.recursive_function_count` | 支撑栈/时序可分析性 |
| `rom_bytes` | SWE.3.BP7 | N/A | `resource_metrics.rom_bytes` | 验证平台资源预算 |
| `ram_bytes` | SWE.3.BP7 | N/A | `resource_metrics.ram_bytes` | 验证运行内存预算 |

## 2. 使用说明

- `analysis.json` 中输出 `traceability_matrix`
- 每项指标附带 `status`（`PASS/FAIL/N/A`），由 Gate 判定结果驱动
- 该矩阵用于 PoC 审查和趋势追踪，不替代正式 ASPICE 审核体系

## 3. 后续扩展

- 扩展到 SWE.1/SWE.2/SWE.6 的文档/测试关联证据
- 增加更细粒度 MISRA 规则编号级映射
- 引入外部静态分析结果并合并到同一追溯表
