# 项目健康、资源容量和风险的联合输入

[装配线联调示例](project-example.json)只含一个虚构项目、一名工程师和一项风险。三个脚本各自读取同一份文件，彼此不会自动传递结果。上游原有样例采用部分嵌套字段，直接用于健康和容量分析会出现项目名空白、周需求为零。复现时请用这里的示例。

在安装后的 `senior-pm` 目录运行下列命令。

```sh
python3 scripts/project_health_dashboard.py references/project-example.json --format json
python3 scripts/resource_capacity_planner.py references/project-example.json --format json
python3 scripts/risk_matrix_analyzer.py references/project-example.json --format json
```

## 如何读这次结果

- **项目亮黄灯**。P01 计划 8 周，预计延后 7 天，预计总成本 11 万元，超预算 10%。健康分 `composite_score` 为 74.95，`rag_status` 为 `amber`。进度和预算各占 25%，范围和质量各占 20%，风险占 10%。
- **每周还差 2.8 小时**。192 小时平摊到 8 周，每周需 24 小时。脚本默认从每周 40 小时扣除 47% 的会议、休假等开销，余下 21.2 小时已全部安排。若现场有实际可用工时，按实数另算并说明差异。这一缺口反映全周期均摊值，临近交付应另核剩余工时和剩余周数。
- **夹具迟交属于高风险**。R01 的可能性 4 级，影响 5 级，进度类权重 1，得分 20。先确认外协交期和备用夹具，再决定是否加人。这项分值用于排序，不代表预计损失金额。

## 替换成自己的数据

新建一份 JSON，保留以下三个数组。日期按 `YYYY-MM-DD` 填写，金额统一币种和单位。遇到缺失的预算、工时或风险等级，先标出缺口，只算能核实的部分。部分字段缺失时脚本会默认项目按期、预算无偏差或工时需求为零。

| 数据 | 脚本实际读取的字段 |
| --- | --- |
| `projects[]` 项目标识 | 健康脚本读 `project_id`、`project_name`，容量脚本读 `id`、`name`。两套都填，值保持一致。进行中用 `status: in_progress`。 |
| `projects[]` 健康 | 直接填 `planned_start`、`planned_end`、`forecasted_end`、`planned_budget`、`spent_to_date`、`forecasted_total_cost`。按同一口径填写计划与完成项数、缺陷总数、解决数及严重缺陷数。`completion_percentage` 输入 0–100，`test_coverage` 输入 0–1。 |
| `projects[]` 用工 | `start_date` 和 `target_end_date` 表示排期起止。`estimated_hours` 填全周期工时，`complexity` 为 `simple` 时系数为 1，默认 `moderate` 会放大至 1.2 倍。`current_allocation[]` 每条填 `resource_id` 和 `hours_per_week`。 |
| `resources[]` 资源 | `id` 对应分配记录，`skills` 对应项目 `required_skills`。`max_hours_per_week` 填扣减前工时，`current_utilization` 填有效工时占用比例 0–1。脚本内置的岗位时薪仅供演示。 |
| `risks[]` 风险 | 每项填标识、标题、类别、责任人、状态及措施，`probability` 和 `impact` 各填 1–5 的整数。示例将这唯一一项风险的分数手动写入 `projects[].risk_score`。多风险情形需先确定项目评分口径。 |

复核时先检查各份输出的 `summary.error`，再核对项目名、需求工时和风险条数。即使命令返回成功，脚本也可能将输入错误写在结果里。关键数据对不上时，暂停引用分数并回查字段。
