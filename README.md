# project_metrics

面向嵌入式汽车电子（C/C++）代码工程的离线度量工具 PoC。  
目标是输出可解释的质量风险与资源性能指标，并建立 ASPICE + MISRA 核心追溯矩阵。

## 已实现能力

- CLI 子命令：`analyze` / `report` / `diff`
- 输入层：
  - 源码目录扫描（C/C++）
  - Git 历史指标（可开关）
  - linker map / build log 资源指标解析
- 引擎层：
  - 质量指标：复杂度、函数长度、重复率、注释率、`goto`、魔法数、全局变量、递归函数、热点文件
  - 资源指标：`ROM/RAM/text/data/bss`
  - 风险评分：默认阈值 + 可配置阈值 + Gate 判定
  - 追溯映射：ASPICE `SWE.3/SWE.4/SWE.5` + MISRA 分类（核心版）
- 输出层：
  - 结构化 JSON（机器消费）
  - HTML 报告（人读）
- CI 集成样例：`jenkins/Jenkinsfile.example`

## 快速开始

### 1) 安装（优先国内镜像）

```bash
python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install -U pip
python -m pip install .
```

如需 YAML 配置解析（`project-metrics.yaml`），安装可选依赖：

```bash
python -m pip install ".[yaml]"
```

### 2) 运行分析

```bash
metrics-tool analyze \
  --src ./examples \
  --git off \
  --build-artifacts ./examples \
  --config ./project-metrics.yaml \
  --output ./reports/analysis.json
```

### 3) 生成 HTML 报告

```bash
metrics-tool report \
  --input ./reports/analysis.json \
  --format html \
  --out ./reports
```

### 4) 生成差异报告

```bash
metrics-tool diff \
  --base ./reports/analysis.json \
  --target ./reports/analysis.json \
  --out ./reports/diff.json
```

## CLI 接口

```text
metrics-tool analyze --src <path> --git <on|off> --build-artifacts <path>
metrics-tool report --input <analysis.json> --format <html|json> --out <path>
metrics-tool diff --base <analysis.json> --target <analysis.json> --out <path>
```

## 配置文件

默认配置文件：`project-metrics.yaml`

关键字段：

- `source`: 扫描后缀与排除目录
- `git`: 历史窗口
- `thresholds`: Gate 阈值
- `output`: 报告渲染选项

## 国内镜像建议（开发环境）

- `pip`: `https://pypi.tuna.tsinghua.edu.cn/simple`
- `npm`: `https://registry.npmmirror.com`
- `docker`: 建议配置企业内网镜像或国内镜像加速器（见 `docs/deployment/deployment_and_faq.md`）

## 文档目录

- 竞品分析：`docs/research/competitor_analysis.md`
- 需求场景：`docs/research/requirements_and_scenarios.md`
- 指标算法：`docs/research/metrics_algorithm_definition.md`
- 追溯矩阵：`docs/research/aspice_misra_core_traceability.md`
- 开发规划：`docs/planning/development_plan.md`
- 用户文档：`docs/user/user_guide.md`
- 维护者文档：`docs/maintainer/maintainer_guide.md`
- 部署与 FAQ：`docs/deployment/deployment_and_faq.md`
