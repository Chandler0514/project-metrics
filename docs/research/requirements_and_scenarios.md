# 需求与场景说明（PoC）

- 版本：v0.1
- 日期：2026-03-17

## 1. 目标用户

- 开发工程师：关注热点文件、复杂度、资源超标风险、增量变化
- 质量工程师：关注 Gate 结果、阈值依据、追溯矩阵与审查证据

## 2. 典型场景

### 场景 A：本地分析

- 输入：本地源码目录 + 可选 map/log + 可选 Git 历史
- 产出：`analysis.json` + `report.html`
- 价值：开发者在提交前发现高风险模块

### 场景 B：Jenkins 流水线分析

- 输入：CI 工作区源码 + 构建产物
- 产出：归档 JSON/HTML 报告
- 价值：把质量风险可视化并形成门禁依据

## 3. 边界与约束

- 单仓库 PoC
- 全离线处理
- 运行环境：Windows + Linux
- 主语言：C/C++
- 不强依赖 `compile_commands.json`

## 4. 输入输出定义

输入：

- `--src`: 源码目录（必选）
- `--git`: `on/off`
- `--build-artifacts`: map/log 所在目录或文件（可选）
- `--config`: `project-metrics.yaml`（可选）

输出：

- 分析快照：`analysis.json`
- 报告文件：`report.html`（或 JSON 复制输出）
- 对比报告：`diff.json`

## 5. 非功能需求（PoC）

- 可解释：每项 Gate 有 `actual/threshold/description`
- 可配置：阈值和扫描范围可外部配置
- 可集成：CLI 无状态执行，可直接被 Jenkins 调用
