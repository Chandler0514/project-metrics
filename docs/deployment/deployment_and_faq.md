# 部署指导与常见问题排查

- 文档版本：v0.1
- 更新日期：2026-03-17

## 1. 环境要求

- Python >= 3.10
- 可选：Git（启用 `--git on` 时）

## 2. 本地部署（离线/内网建议）

### 2.1 pip 镜像

```bash
python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install -U pip
python -m pip install .
python -m pip install ".[yaml]"
```

### 2.2 npm 镜像（若后续前端报表扩展）

```bash
npm config set registry https://registry.npmmirror.com
```

### 2.3 docker 镜像（若后续容器化部署）

`/etc/docker/daemon.json` 示例：

```json
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
    "https://hub-mirror.c.163.com"
  ]
}
```

## 3. Jenkins 集成

- 参考 `jenkins/Jenkinsfile.example`
- 核心步骤：
  1. 安装工具
  2. 运行 `metrics-tool analyze`
  3. 运行 `metrics-tool report`
  4. 归档 `reports/**/*`

## 4. FAQ

### Q1: `YAML parsing requires PyYAML`

原因：未安装 YAML 可选依赖。  
处理：

```bash
python -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple ".[yaml]"
```

### Q2: `Path not found` / 无输出

原因：`--src` 或 `--build-artifacts` 指向路径错误。  
处理：检查绝对路径/工作目录，优先用绝对路径。

### Q3: 资源指标全为 0

原因：map/log 格式未被当前解析器覆盖。  
处理：先确认产物存在，再补充解析规则（维护者可扩展 parser）。

### Q4: Git 指标不可用

原因：目录不是 Git 工作树，或未安装 Git。  
处理：确认仓库环境，或使用 `--git off` 跳过。
