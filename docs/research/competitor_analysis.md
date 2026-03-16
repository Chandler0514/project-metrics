# 竞品分析报告（PoC 阶段）

- 版本：v0.1
- 日期：2026-03-17
- 目标：为嵌入式汽车电子代码度量工具的 PoC 选定能力边界，明确自研与可替换接口。

## 1. 分析范围

本次对比聚焦以下维度：

- 是否支持离线/本地部署
- C/C++（嵌入式场景）适配能力
- MISRA 支持深度
- ASPICE/ISO 26262 证据链支撑能力
- ROM/RAM 等资源指标支持
- Jenkins/CI 集成能力
- 扩展性（规则、策略、接口）
- 成本与许可证风险

## 2. 竞品池

商业类：

- Perforce QAC
- Klocwork
- Coverity
- Polyspace（MathWorks）
- SonarQube Server（CFamily）

开源类：

- Cppcheck
- CodeChecker（Clang 生态）

## 3. 能力矩阵（PoC 结论导向）

说明：`高`=原生支持强；`中`=可做但依赖配套或二次集成；`低`=非重点能力。

| 工具 | 离线部署 | C/C++嵌入式 | MISRA | ASPICE/ISO26262证据链 | ROM/RAM | Jenkins/CI | 扩展性 | 成本 |
|---|---|---|---|---|---|---|---|---|
| Perforce QAC | 高 | 高 | 高 | 中-高 | 低 | 中-高 | 中 | 高 |
| Klocwork | 高 | 高 | 高 | 中 | 低 | 中 | 中 | 高 |
| Coverity | 高 | 高 | 高 | 高 | 低 | 中（插件迁移中） | 高 | 高 |
| Polyspace | 高 | 高 | 高 | 中-高 | 低 | 中 | 中 | 高 |
| SonarQube Server | 高 | 中-高 | 中（依赖规则与版本） | 中 | 低 | 高 | 高 | 中 |
| Cppcheck | 高 | 中 | 中-低（需规则配置） | 低 | 低 | 高 | 中 | 低 |
| CodeChecker | 高 | 中-高 | 低（依赖外部规则链） | 低 | 低 | 高 | 高 | 低 |

## 4. 关键观察

- 商业工具在 MISRA、合规报告、审核证据链方面成熟，但采购与引入成本高，且部分能力深度绑定工具生态。
- 开源工具在离线、CI 友好性和可扩展性方面优势明显，但汽车行业合规“可审计证据链”通常需要二次建设。
- 资源度量（ROM/RAM）在多数静态分析工具中不是核心强项，通常仍需结合 map/log/size 产物自定义实现。

## 5. 差距清单（相对本项目目标）

- 缺少“质量风险 + 资源约束 + ASPICE/MISRA 映射”的一体化轻量方案。
- 缺少直接面向 ECU 工程团队的“离线可部署 + Jenkins 即插即用 + JSON/HTML 双输出”统一工具。
- 缺少可控的本地化规则体系（阈值、流程、追溯模板可版本化）。

## 6. 取舍结论（PoC）

自研（本阶段必须落地）：

- 代码质量核心指标引擎（复杂度、函数规模、重复度、规范代理指标）
- 资源指标引擎（map/log 解析 ROM/RAM/段占用）
- 风险评分与 Gate（默认阈值 + 可配置覆盖）
- ASPICE + MISRA 核心追溯矩阵（SWE.3/SWE.4/SWE.5）
- CLI + HTML/JSON 报告 + Jenkins 示例

预留替换接口（后续可接外部工具）：

- 外部静态分析结果导入适配层（如 SARIF/工具原生 JSON）
- 第三方规则结果融合到统一 Gate 引擎
- 企业级合规报告导出模板

PoC 明确不做项：

- 全量 MISRA 规则“自动判定”替代商业工具
- 全流程 ASPICE 全域过程证据自动化
- 多仓库组织级大盘与长周期存储平台

## 7. 参考资料（官方/一手）

- Sonar CFamily 文档：<https://docs.sonarsource.com/sonarqube-server/analyzing-source-code/languages/c-family/overview>
- Sonar 自托管说明：<https://www.sonarsource.com/get-started/server/>
- Klocwork MISRA 参考：<https://help.klocwork.com/current/en-us/concepts/misracheckerreference.htm>
- Perforce QAC 版本与合规模块：<https://www.perforce.com/products/helix-qac/whats-new-helix-qac>
- MathWorks MISRA 支持说明：<https://www.mathworks.com/solutions/automotive/standards/misra-c.html>
- Coverity 产品页：<https://www.blackduck.com/static-analysis-tools-sast/coverity.html>
- Coverity 与 ISO 26262 白皮书：<https://www.blackduck.com/resources/white-papers/ISO26262-guidelines.html>
- Jenkins Synopsys Coverity 插件状态：<https://plugins.jenkins.io/synopsys-coverity/>
- Cppcheck Manual：<https://cppcheck.sourceforge.io/manual.html>
- CodeChecker 文档：<https://codechecker.readthedocs.io/en/latest/>
- LDRA ASPICE 技术简报：<https://ldra.com/wp-content/uploads/ldra/Applying_ASPICE_Technical_Briefing_V2js.pdf>
