# 用户指南

- 文档版本：v0.1
- 更新日期：2026-03-17

## 1. 工具能力

当前版本支持：

- 分析 C/C++ 工程质量指标
- 解析 map/log 资源占用指标（ROM/RAM）
- 计算风险评分与 Gate 判定
- 输出 ASPICE+MISRA 核心追溯矩阵
- 生成 JSON/HTML 报告
- 对比两份分析结果输出 `diff.json`

## 2. 安装

```bash
python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install -U pip
python -m pip install .
python -m pip install ".[yaml]"
```

## 3. 常用命令

分析：

```bash
metrics-tool analyze \
  --src <源码目录> \
  --git on \
  --build-artifacts <map或log目录> \
  --config project-metrics.yaml \
  --output reports/analysis.json
```

生成 HTML 报告：

```bash
metrics-tool report \
  --input reports/analysis.json \
  --format html \
  --out reports
```

结果对比：

```bash
metrics-tool diff \
  --base reports/base_analysis.json \
  --target reports/new_analysis.json \
  --out reports/diff.json
```

## 4. 输出说明

- `analysis.json`：完整指标、Gate、追溯矩阵
- `report.html`：风险概览 + 指标细节 + 热点文件 + 追溯矩阵
- `diff.json`：关键指标变化（改进/恶化/不变）

## 5. 注意事项

- 当前 MISRA 为代理指标，不替代完整规则检查工具
- 资源指标准确性依赖构建产物格式
- 建议在 CI 中归档 JSON 和 HTML 以保留审查证据
