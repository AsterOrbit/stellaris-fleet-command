# FleetCommand AI 控制接口协议

> 供外部 AI 代理（MiMo / Claude / Codex 等）连接游戏、读取状态、下发指令的接口规范。
> 版本：v0.1 | 日期：2026-12-13

---

## 1. 接口架构

```
┌──────────────┐     读取 game.log     ┌──────────────────┐
│   AI 代理     │ ◄──────────────────── │   群星游戏进程     │
│  (MiMo等)    │                       │                  │
│              │ ────────────────────► │  FleetCommand    │
│              │   控制台 effect 命令   │  MOD             │
└──────────────┘                       └──────────────────┘
```

**通信机制**：
- **状态读取**：MOD 通过 `log` 效果将状态写入 `game.log`，AI 解析 `[FC_AI]` 前缀行
- **指令下发**：AI 通过游戏控制台执行 `effect fc_ai_cmd_* = yes` 命令
- **轮询频率**：MOD 每月自动导出一次；AI 可随时手动触发 `fc_ai_cmd_dump_state`

---

## 2. 文件路径

| 文件 | 路径 | 用途 |
|------|------|------|
| 状态日志 | `Documents/Paradox Interactive/Stellaris/logs/game.log` | MOD 写入状态，AI 读取 |
| 错误日志 | `Documents/Paradox Interactive/Stellaris/logs/error.log` | 调试用 |

---

## 3. 状态数据格式

MOD 写入 `game.log` 的结构化数据行，以 `FC_AI` 为前缀。

### 3.1 舰队汇总状态

```
FC_AI|STATE|fleets=5|alpha=2|beta=1|gamma=1|patrolling=2|reinforcing=3|beacons=3
```

| 字段 | 含义 |
|------|------|
| `fleets` | 己方舰队总数 |
| `alpha` / `beta` / `gamma` | 各编组舰队数 |
| `patrolling` | 巡逻中舰队数 |
| `reinforcing` | 增援监控中舰队数 |
| `beacons` | 已部署巡逻信标数 |

### 3.2 协议状态

```
FC_AI|STATE|doctrine=swarm
FC_AI|STATE|patrol_protocol=active
FC_AI|STATE|reinforce_protocol=active
FC_AI|STATE|deploy_target=set
```

| 字段 | 可能值 |
|------|--------|
| `doctrine` | `swarm` / `bastion` / `artillery` / `raider` / `anvil` / `carrier` / `none` |
| `patrol_protocol` | `active` / `inactive` |
| `reinforce_protocol` | `active` / `inactive` |
| `deploy_target` | `set` / `none` |

### 3.3 资源快照

```
FC_AI|STATE|energy=1200|alloys=450|influence=85
```

### 3.4 舰队详细信息（手动触发）

```
FC_AI|FLEET|name=1st Fleet|size=25|stance=aggressive
FC_AI|FLEET_END
```

### 3.5 状态块结束标记

```
FC_AI|STATE_END
```

---

## 4. 指令接口（控制台命令）

所有指令通过游戏控制台执行（按 \` 键打开）：

```
effect <命令名> = yes
```

### 4.1 编组指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_group_alpha = yes` | 当前星系舰队编入 Alpha 群 |
| `effect fc_ai_cmd_group_beta = yes` | 当前星系舰队编入 Beta 群 |
| `effect fc_ai_cmd_group_gamma = yes` | 当前星系舰队编入 Gamma 群 |

### 4.2 巡逻指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_start_patrol = yes` | 启动全部编组舰队巡逻 |
| `effect fc_ai_cmd_stop_patrol = yes` | 停止全部巡逻 |

### 4.3 调动指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_deploy_all = yes` | 全编组调动至终点 |
| `effect fc_ai_cmd_deploy_alpha = yes` | Alpha 群调动 |
| `effect fc_ai_cmd_deploy_beta = yes` | Beta 群调动 |
| `effect fc_ai_cmd_deploy_gamma = yes` | Gamma 群调动 |

### 4.4 条令指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_doctrine_swarm = yes` | 切换蜂群条令 |
| `effect fc_ai_cmd_doctrine_bastion = yes` | 切换堡垒条令 |
| `effect fc_ai_cmd_doctrine_artillery = yes` | 切换狙击条令 |
| `effect fc_ai_cmd_doctrine_raider = yes` | 切换游骑条令 |
| `effect fc_ai_cmd_doctrine_anvil = yes` | 切换铁砧条令 |
| `effect fc_ai_cmd_doctrine_carrier = yes` | 切换载机条令 |

### 4.5 增援指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_reinforce_on = yes` | 开启自动增援 |
| `effect fc_ai_cmd_reinforce_off = yes` | 关闭自动增援 |

### 4.6 战斗角色指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_role_vanguard = yes` | 分配前锋角色 |
| `effect fc_ai_cmd_role_main = yes` | 分配主力角色 |
| `effect fc_ai_cmd_role_support = yes` | 分配支援角色 |
| `effect fc_ai_cmd_role_flanker = yes` | 分配游击角色 |

### 4.7 状态指令

| 命令 | 说明 |
|------|------|
| `effect fc_ai_cmd_dump_state = yes` | 手动触发一次状态导出 |

### 4.8 帝国自动建设指令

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

---

## 5. AI 操作流程

### 5.1 标准轮询循环

```
1. 读取 game.log，解析 [FC_AI] 行
2. 分析当前状态（舰队数/编组/条令/资源）
3. 根据战略决策选择指令
4. 通过控制台执行 effect 命令
5. 等待下一个月度导出，或手动触发 dump_state
```

### 5.2 典型作战指令序列

```
# 场景：蜂群战术 + 全舰队突击
effect fc_ai_cmd_doctrine_swarm = yes
effect fc_ai_cmd_group_alpha = yes
effect fc_ai_cmd_deploy_all = yes

# 场景：防线部署
effect fc_ai_cmd_doctrine_bastion = yes
effect fc_ai_cmd_role_vanguard = yes   # 前锋舰队
effect fc_ai_cmd_role_main = yes       # 主力舰队
effect fc_ai_cmd_start_patrol = yes

# 场景：战后补员
effect fc_ai_cmd_reinforce_on = yes
```

---

## 6. 错误处理

| 情况 | 处理 |
|------|------|
| 日志无 `[FC_AI]` 行 | MOD 未加载或游戏未运行，检查 MOD 启用状态 |
| 指令无响应 | 检查控制台是否开启（`debug_mode`），检查命令拼写 |
| 状态字段缺失 | 读取完整状态块（到 `STATE_END`），缺失字段视为默认值 |
| 舰队操作无效 | 确认有舰队在目标星系（编组/角色指令需先定位） |

---

## 7. 扩展接口（规划中）

| 功能 | 状态 | 说明 |
|------|------|------|
| 自定义指令脚本 | 规划 | AI 写入指令文件，MOD 批量执行 |
| 战斗结果回报 | 规划 | 战斗结束后导出损失/击毁数据 |
| 星图状态导出 | 规划 | 导出星系/星门/敌方舰队位置 |
| 舰队移动追踪 | 规划 | 实时舰队位置与 ETA |
| WebSocket 实时通道 | 远期 | 替代日志轮询，实时双向通信 |

---

*接口协议 v0.1 — 配合 FleetCommand MOD 使用*
