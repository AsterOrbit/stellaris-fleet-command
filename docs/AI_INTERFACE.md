# FleetCommand 控制台与日志接口

[返回项目总览](../README.md) · [游戏内操作与限制](../mod/README.md)

本接口供单机非铁人环境调试。仓库提供 31 个脚本入口，不包含自动连接控制台、读取存档或执行决策的外部程序。脚本仍需在 3.14 游戏内验证。

## 命令作用域

- 编组和指派角色时，选中己方单支军事舰队再执行。需要按星系批量操作时，请使用殖民地决议。
- 其他命令在玩家国家作用域执行，先取消选中舰队、星球等对象。巡逻信标和调动终点要先通过殖民地决议设置。
- 控制台直接调用脚本会绕过法令的启用费用。增援、建设等操作本身仍可能消耗资源。即使关闭自动建设，手动执行建设轮次也可能改变星球和星港，但不会覆盖月度历史样本。

## 日志读取

在文档目录下的 `Paradox Interactive\Stellaris\logs\game.log` 中查找 `FC_AI|`。忽略游戏添加的时间和文件前缀。每月自动输出汇总。手动导出还会在汇总之后逐舰队列出名称与船数。以下为格式示例，数值仅作演示。

```text
FC_AI|STATE|fleets=4|alpha=1|beta=1|gamma=0|patrolling=1|reinforcing=2|beacons=2
FC_AI|STATE|doctrine=swarm
FC_AI|STATE|patrol_protocol=active
FC_AI|STATE|reinforce_protocol=active
FC_AI|STATE|deploy_target=set
FC_AI|STATE|energy=500|alloys=800|influence=120
FC_AI|STATE_END
FC_AI|FLEET|name=第一舰队|size=8
FC_AI|FLEET|name=第二舰队|size=6
FC_AI|FLEET|name=科研一号|size=1
FC_AI|FLEET|name=科研二号|size=1
FC_AI|FLEET_END
```

- `fleets` 包含所有己方舰队。巡逻与增援数量按舰队标记统计。未选条令时为 `none`，协议关闭时为 `inactive`，没有终点时为 `none`。
- 多数命令返回 `FC_AI|CMD|命令名|requested` 或 `rejected`。前者仅表示脚本已接受请求。调动还输出 `FC_AI|DEPLOY|count=数量`，实际到达需要另行确认。
- 建设查询单独输出三行 `FC_AI|BUILD_STATUS|`，依次包含 `planets` 和 `constructing`、`priority`、`auto_build`。其中施工数量统计有建筑施工的星球。具体建设和科研船招募记录另用 `FC_BUILD|` 与 `FC_SCIENCE|` 前缀。

## 命令列表

### 1 编组指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_group_alpha = yes` | 选中单支舰队编入 Alpha 群 |
| `effect fc_ai_cmd_group_beta = yes` | 选中单支舰队编入 Beta 群 |
| `effect fc_ai_cmd_group_gamma = yes` | 选中单支舰队编入 Gamma 群 |

### 2 巡逻指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_start_patrol = yes` | 为符合条件的编组舰队开启巡逻 |
| `effect fc_ai_cmd_stop_patrol = yes` | 停止追加巡逻命令 |

### 3 调动指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_deploy_all = yes` | 全编组调动至终点 |
| `effect fc_ai_cmd_deploy_alpha = yes` | Alpha 群调动 |
| `effect fc_ai_cmd_deploy_beta = yes` | Beta 群调动 |
| `effect fc_ai_cmd_deploy_gamma = yes` | Gamma 群调动 |

### 4 条令指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_doctrine_swarm = yes` | 切换蜂群条令 |
| `effect fc_ai_cmd_doctrine_bastion = yes` | 切换堡垒条令 |
| `effect fc_ai_cmd_doctrine_artillery = yes` | 切换狙击条令 |
| `effect fc_ai_cmd_doctrine_raider = yes` | 切换游骑条令 |
| `effect fc_ai_cmd_doctrine_anvil = yes` | 切换铁砧条令 |
| `effect fc_ai_cmd_doctrine_carrier = yes` | 切换载机条令 |

### 5 增援指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_reinforce_on = yes` | 开启自动增援 |
| `effect fc_ai_cmd_reinforce_off = yes` | 关闭自动增援 |

### 6 战斗角色指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_role_vanguard = yes` | 分配前锋角色 |
| `effect fc_ai_cmd_role_main = yes` | 分配主力角色 |
| `effect fc_ai_cmd_role_support = yes` | 分配支援角色 |
| `effect fc_ai_cmd_role_flanker = yes` | 分配游击角色 |

### 7 状态指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_dump_state = yes` | 手动触发一次状态导出 |

### 8 帝国自动建设指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_build_on = yes` | 开启自动建设 |
| `effect fc_ai_cmd_build_off = yes` | 关闭自动建设 |
| `effect fc_ai_cmd_build_cycle = yes` | 手动触发一轮建设 |
| `effect fc_ai_cmd_build_priority_alloys = yes` | 优先合金（军事） |
| `effect fc_ai_cmd_build_priority_energy = yes` | 优先能源 |
| `effect fc_ai_cmd_build_priority_research = yes` | 优先科研 |
| `effect fc_ai_cmd_build_priority_minerals = yes` | 优先矿物 |
| `effect fc_ai_cmd_build_priority_balanced = yes` | 重置为综合发展 |
| `effect fc_ai_cmd_build_status = yes` | 导出建设状态到日志 |
