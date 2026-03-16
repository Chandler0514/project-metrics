# 维护者指南

- 文档版本：v0.1
- 更新日期：2026-03-17

## 1. 代码结构

- `src/project_metrics/cli.py`：命令行入口
- `src/project_metrics/runner.py`：分析流程编排
- `src/project_metrics/analyzers/`：输入解析与指标提取
- `src/project_metrics/scoring.py`：Gate 与风险评分
- `src/project_metrics/traceability.py`：ASPICE+MISRA 核心追溯
- `src/project_metrics/report.py`：HTML/JSON 报告
- `src/project_metrics/diffing.py`：快照差异分析
- `tests/`：单元与集成测试

## 2. 维护流程

每次代码提交前：

1. 更新 `docs/planning/development_plan.md` 进度与下一步计划
2. 同步 `docs/user/user_guide.md` 的“已实现功能”
3. 同步 `docs/maintainer/maintainer_guide.md` 的实现结构变化

每次推送远端或发版后：

1. 更新 `docs/deployment/deployment_and_faq.md`
2. 增补发布版本的部署差异与故障排查记录

新增工具/依赖安装后：

1. 记录版本、安装命令、手工步骤至 `docs/ops/tool_installation_log.md`

## 3. 扩展建议

- 扩展源码分析器：新增规则时优先放入 `analyzers/source_analyzer.py`
- 扩展资源解析器：按工具链拆分 parser 子模块（GCC/IAR/Keil）
- 扩展追溯矩阵：在 `traceability.py` 维护指标到条目的映射
- 引入外部结果：在 `runner.py` 增加导入与融合管道

## 4. 质量门槛

- 新功能需包含最少一条单元测试
- CLI 改动需更新 `tests/test_cli_integration.py`
- 变更配置字段需同步更新 `project-metrics.yaml` 与 README
