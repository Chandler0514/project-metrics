# 工具与依赖安装记录

- 文档版本：v0.1
- 更新日期：2026-03-17

## 1. 当前项目依赖

- Python：要求 `>=3.10`
- 包安装方式：`pip install .`
- 可选包：`PyYAML>=6.0`（用于读取 YAML 配置）

## 2. 人工安装步骤（可复用）

### 2.1 pip 国内镜像配置

```bash
python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2.2 安装项目

```bash
python -m pip install -U pip
python -m pip install .
python -m pip install ".[yaml]"
```

## 3. 变更记录

- 2026-03-17：初始化安装记录模板，尚无额外系统级工具安装
