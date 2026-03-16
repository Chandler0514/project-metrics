# 指标与算法定义（PoC）

- 版本：v0.1
- 日期：2026-03-17

## 1. 质量指标

### 1.1 复杂度与结构

- `avg_cyclomatic_complexity`
  - 定义：函数圈复杂度均值
  - 近似算法：`1 + if/for/while/case/catch + && + || + ?` 计数
- `max_cyclomatic_complexity`
  - 定义：函数圈复杂度最大值
- `max_function_length`
  - 定义：函数最大行数（基于大括号范围）
- `max_nesting_depth`
  - 定义：块嵌套最大深度（基于 `{}`）

### 1.2 可维护性与规范代理

- `duplication_ratio`
  - 定义：重复代码行（规范化后）/ 代码总行数
- `comment_ratio`
  - 定义：注释行 / 代码行
- `goto_count`
  - 定义：`goto` 关键字出现次数
- `magic_number_count`
  - 定义：代码中的整数常量个数（忽略 0/1/-1）
- `global_variable_count`
  - 定义：文件作用域非 `const` 全局变量估计数
- `recursive_function_count`
  - 定义：函数体内自调用函数个数

### 1.3 热点文件

- `risk_index = complexity*0.6 + function_length*0.2 + nesting*3.0`
- 取 Top10 作为审查优先对象

## 2. 资源指标

数据源：linker map / build log

- `text_bytes`: `.text` 段
- `rodata_bytes`: `.rodata` 段
- `data_bytes`: `.data` 段
- `bss_bytes`: `.bss` 段
- `rom_bytes`: `ROM_TOTAL` 或 `text + rodata + data`
- `ram_bytes`: `RAM_TOTAL` 或 `data + bss`

## 3. 风险评分

基础分：100

- 每个 Gate 失败按权重扣分
- 最低分 0
- 风险等级：
  - `LOW`: `>=85`
  - `MEDIUM`: `70-84.99`
  - `HIGH`: `50-69.99`
  - `CRITICAL`: `<50`

默认 Gate（可配置）：

- 复杂度、函数长度、重复率、`goto`、魔法数/KLOC、全局变量、递归函数、注释率
- 资源指标（当 map/log 可用时启用）：ROM、RAM

## 4. 局限性说明（PoC）

- 当前是词法/文本近似，不等价于完整语义分析
- MISRA 判定为“代理指标”而非全规则静态分析结论
- 资源解析依赖构建产物格式，可能需适配不同工具链输出
