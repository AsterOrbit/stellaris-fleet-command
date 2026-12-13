# 《舰队指挥 / Fleet Command》MOD 设计文档

> 群星（Stellaris）舰队指挥与调度系统 MOD
> 版本：v0.1 设计稿 | 日期：2026-12-13

---

## 1. 项目概述

### 1.1 定位

原版群星的舰队操作痛点：逐个舰队点目的地、无巡逻路线、无批量调动、战损后手动补员。本 MOD 提供一套**舰队指挥系统**，覆盖编组、巡逻、快速调动、自动增援、战斗条令五大模块，纯增量实现，不修改原版文件，兼容其他 MOD。

### 1.2 目标用户

- 中后期多舰队作战的玩家
- 希望减少微操、专注战略决策的玩家

### 1.3 技术约束

| 约束 | 说明 |
|------|------|
| 脚本系统 | Paradox Clausewitz 脚本（.txt + .yml） |
| UI 层 | 原版脚本无自定义窗口能力，交互通过 **决议 / 法令 / 特殊项目** 实现 |
| 兼容性 | 不覆盖原版文件，全部新增 namespace `fc_` 前缀 |
| 目标版本 | Stellaris 3.14+（`supported_version` 可调） |

---

## 2. 核心功能设计

### 2.1 舰队编组（Fleet Grouping）

**玩法**：为舰队打编组标记，后续巡逻/调动/条令可按编组筛选。

| 操作 | 交互方式 | 效果 |
|------|----------|------|
| 标记编组 A/B/C | 星堡决议「整编舰队至 Alpha/Beta/Gamma 群」 | 停泊于该星系的舰队获得 `fc_group_alpha` 等 flag |
| 清除编组 | 星堡决议「解除舰队编组」 | 移除编组 flag |
| 自动编组 | 法令「全员入列」 | 所有未编组舰队自动归入 Alpha 群 |

**技术实现**：
- `common/decisions/`：星堡决议，scope 为 starbase，通过 `random_fleet_in_orbit` 作用于停泊舰队
- 舰队 flag：`set_fleet_flag = fc_group_alpha`
- 编组上限 3 组（Alpha / Beta / Gamma），可扩展

### 2.2 巡逻路线（Patrol Route）

**玩法**：在恒星系部署「巡逻信标」，指派舰队后自动沿线循环移动。

| 操作 | 交互方式 | 效果 |
|------|----------|------|
| 部署巡逻信标 | 星堡决议「部署巡逻信标」 | 该恒星系获得 `fc_patrol_beacon` flag + 顺序编号 |
| 撤销信标 | 星堡决议「撤除巡逻信标」 | 移除 flag |
| 启动巡逻 | 帝国法令「启动巡逻协议」 | 标记编组舰队获得 `fc_patrol_active` flag，进入巡逻循环 |
| 停止巡逻 | 关闭法令 | 舰队停止循环，保留当前位置 |

**巡逻循环逻辑**：

```
舰队位于信标 N → 到达事件触发 → 查找信标 N+1（按编号顺序，末位回到首位）→ 移动指令
```

- 巡逻中舰队 stance 设为 `aggressive`（遇敌自动接战）
- 战斗结束后自动恢复巡逻
- 信标数量上限 8 个（编号 1–8）

**技术实现**：
- `common/on_actions/`：挂接 `on_fleet_entered_system`（或月度脉冲兜底）
- `events/fc_patrol_events.txt`：巡逻推进事件链
- `common/scripted_effects/`：`fc_advance_patrol`——查找下一个信标并下达移动

### 2.3 快速调动（Rapid Deployment）

**玩法**：在目标恒星系标记「部署终点」，一键令指定编组（或全部）舰队齐头并进。

| 操作 | 交互方式 | 效果 |
|------|----------|------|
| 标记部署终点 | 星堡决议「设定快速调动终点」 | 恒星系获得 `fc_deployment_target` flag |
| 执行调动 | 帝国法令「执行快速调动」 | 目标编组舰队同时获得移动指令 |
| 指定编组 | 法令有 4 档：全部 / Alpha / Beta / Gamma | 对应 filter |

**技术实现**：
- `common/scripted_effects/`：`fc_execute_rapid_deployment`
  - scope 为 country
  - `every_owned_fleet`，limit 按编组 flag 过滤
  - `move_to` 目标系统
- 法令激活后触发一次事件，事件结束法令自动关闭（单次执行）

### 2.4 自动增援（Auto-Reinforcement）

**玩法**：舰队战损后，系统自动在最近的友方星堡补充舰船，无需手动点「增援」。

| 操作 | 交互方式 | 效果 |
|------|----------|------|
| 开启自动增援 | 帝国法令「自动增援协议」 | 所有编组舰队进入自动补员监控 |
| 关闭 | 法令关闭 | 停止自动补员 |
| 增援阈值 | 配置项（默认：舰船数低于编成 80% 触发） | 达到阈值时自动补造舰船 |

**增援逻辑**：

```
月度脉冲 → 检查每个 fc_reinforce_active 舰队的舰船数
  → 若 fleet_size < fc_target_size × 0.8
  → 在最近友方星堡 create_ship 补充（按缺失舰种优先补主力舰）
  → 设置舰队移动回集结点
```

- `fc_target_size`：舰队首次标记时记录舰船总数为基准
- 补充舰种优先级：战列 > 巡洋 > 驱逐 > 护卫（缺啥补啥）
- 每次补充最多 5 艘（防止刷船）

**技术实现**：
- `events/fc_reinforce_events.txt`：月度增援检查事件
- `common/scripted_effects/`：`fc_reinforce_fleet`——计算缺口、生成舰船
- `create_ship = { design = "NAME" }` 生成标准舰型

### 2.5 战斗条令预设（Combat Doctrine Presets）

**玩法**：帝国级条令开关，切换整个舰队的战斗风格。6 种预设，互斥切换。

| 条令 | 风格定位 | 加成 | 惩罚 | 适配舰型 |
|------|----------|------|------|----------|
| **蜂群 Swarm** | 狼群饱和攻击 | 闪避 +25%、射速 +20%、速度 +15% | 装甲/护盾 −20%、船体 −15% | 护卫、驱逐 |
| **堡垒 Bastion** | 钢铁防线 | 装甲 +30%、护盾 +30%、船体 +20% | 速度 −15%、射速 −10% | 战列、泰坦 |
| **狙击 Artillery** | 远程火力覆盖 | 射程 +25%、伤害 +20% | 装甲/护盾 −15%、速度 −10% | 火炮巡洋、战列 |
| **游骑 Raider** | 高速突袭打带跑 | 速度 +30%、闪避 +20%、脱离率 +15% | 伤害 −15%、船体 −20% | 护卫、护卫舰 |
| **铁砧 Anvil** | 均衡战列线 | 伤害 +10%、装甲/护盾 +10% | 无惩罚 | 全舰型通用 |
| **载机 Carrier** | 舰载机投射 | 舰载机伤害 +30%、舰载机耐久 +20% | 主炮伤害 −10% | 载机舰、战列 |

**技术实现**：
- `common/static_modifiers/`：每个条令一个 modifier 块
- `common/edicts/`：6 个互斥法令（帝国级开关）
- 法令激活时 `add_modifier` 作用于 country scope（影响所有舰船）
- 本地化：条令名称 + 效果说明 + 叙事文本

**数值平衡原则**：
- 加成幅度 10%–30%，惩罚对称
- 蜂群高风险高回报，堡垒高生存低机动
- 铁砧为「无脑默认选项」，不惩罚新手

### 2.6 多舰队编队战斗（Multi-Fleet Formation Combat）

**玩法**：为每支舰队指定**战斗角色**，多支舰队在同一星系协同作战时触发角色配合加成。不同条令有不同的编队逻辑。

#### 战斗角色（Combat Roles）

| 角色 | flag | 定位 | 基础加成 |
|------|------|------|----------|
| **前锋** Vanguard | `fc_role_vanguard` | 吸引火力、拦截、屏卫 | 闪避 +15%、护盾 +10% |
| **主力** Main Line | `fc_role_main` | 战列线核心输出 | 伤害 +15%、装甲 +10% |
| **支援** Support | `fc_role_support` | 远程火力/舰载机投射 | 射程 +20%、舰载机伤害 +15% |
| **游击** Flanker | `fc_role_flanker` | 侧翼包抄、打带跑 | 速度 +25%、闪避 +15%、脱离率 +10% |

**角色分配**：星堡决议「指派战斗角色」→ 停泊舰队获得对应 role flag。每支舰队同一时间只能承担一个角色。

#### 条令 × 编队配合逻辑

| 条令 | 编队策略 | 协同加成 |
|------|----------|----------|
| **蜂群 Swarm** | 全员游击，饱和围攻 | 每多 1 支参战舰队全队伤害 +5%（上限 5 支 +25%），全部舰队闪避 +10% |
| **堡垒 Bastion** | 前锋扛线 + 主力输出 + 支援后排 | 前锋在场时主力伤害 +10%；支援在场时前锋护盾 +15% |
| **狙击 Artillery** | 支援先手开火 + 前锋维持距离 | 支援在场时全队射程 +15%；前锋在场时敌方命中 −10% |
| **游骑 Raider** | 双游击侧击 | 2 支以上游击舰队同时参战：速度 +20%、脱离率 +15% |
| **铁砧 Anvil** | 前锋 + 主力标准战列线 | 前锋+主力同场：伤害 +8%、装甲 +8% |
| **载机 Carrier** | 支援提供空中掩护 + 主力推进 | 支援在场时全队护盾 +10%、舰载机伤害 +15% |

**技术实现**：
- 舰队 role flag：`fc_role_vanguard` / `fc_role_main` / `fc_role_support` / `fc_role_flanker`
- 星堡决议分配角色（scope: starbase → `random_fleet_in_orbit`）
- `common/static_modifiers/`：角色基础加成 + 条令协同加成
- `events/fc_combat_coordination_events.txt`：检测同星系多舰队角色组合，动态应用协同 modifier
- 检测时机：`on_fleet_entered_system` + 月度脉冲兜底

#### 编队战斗数据流

```
舰队进入星系 → on_fleet_entered_system 触发
    → 检测该星系所有己方舰队的 role flag 组合
    → 匹配当前条令的配合规则
    → add_modifier 应用协同加成（限时或持续）
    → 战斗结束/舰队离开 → modifier 自然过期
```

---

## 3. 界面设计（UI）

### 3.1 入口与主面板

**入口**：顶栏新增「舰队指挥」按钮，点击打开主面板。

**主面板布局**（720×520）：

```
┌─────────────────────────────────────────────────┐
│  舰队指挥 Fleet Command                    [X]  │
├─────────────────────────────────────────────────┤
│  [编组] [巡逻] [调动] [条令] [增援]  ← Tab 栏  │
├─────────────────────────────────────────────────┤
│                                                 │
│  Tab 内容区（随 Tab 切换）                      │
│                                                 │
│  · 编组：三组舰队面板 + 分配按钮               │
│  · 巡逻：信标列表 + 启动/停止巡逻               │
│  · 调动：目标选择 + 编组选择 + 执行按钮         │
│  · 条令：6 宫格条令选择 + 详情面板              │
│  · 增援：开关 + 各编组状态                      │
│                                                 │
└─────────────────────────────────────────────────┘
```

### 3.2 各 Tab 功能区

| Tab | 布局 | 操作 |
|-----|------|------|
| **编组** | 3 个横向面板（Alpha/Beta/Gamma），各显示舰队数 + 分配按钮 | 将当前选中舰队加入/移出编组 |
| **巡逻** | 信标列表（3 槽位）+ 启动/停止按钮 | 查看/移除信标，启停巡逻 |
| **调动** | 目标显示 + 目标设置/清除 + 编组选择（全员/Alpha/Beta/Gamma）+ 执行按钮 | 一键多舰队调动 |
| **条令** | 3×2 条令按钮网格 + 详情面板 | 点击切换条令，详情显示加成/惩罚 |
| **增援** | 开关按钮 + 各编组增援状态列表 | 启停自动增援 |

### 3.3 技术实现

- `interface/fc_main_window.gui` — 主面板窗口定义
- `interface/fc_sprites.gfx` — 图标 sprite 定义
- 基础 UI 元素复用原版 sprite（`GFX_standard_frame_2`、`GFX_small_button` 等）
- 自定义图标预留 DDS 槽位（`gfx/interface/fc_*.dds`）
- 全部中文文本在 localisation 中定义

---

## 4. 战斗视觉特效

### 4.0 设计哲学（参考社区）

参考创意工坊 [原版特效美化](https://steamcommunity.com/sharedfiles/filedetails/?id=3578650189)（作者：世界之轴，1529 订阅）的设计思路：

> **特效美化 ≠ 更炫，而是「降亮度、做减法」**——降低发射/命中亮度，让战斗画面更干净不刺眼。

**FleetCommand 特效原则**：
1. **亮度可控**：发射光效不刺眼，长时间战斗不疲劳（参考原版特效美化的降亮思路）
2. **信息清晰**：不同武器视觉辨识度高（颜色/弹道区分明确）
3. **成就兼容**：特效为纯视觉改动，不影响铁人模式/成就解锁
4. **风格统一**：新特效（条令/角色专属）与原版调性一致，不突兀

**兼容性注意**：
- 不兼容同样修改武器特效的 MOD（如原版特效美化、ASB）
- 使用原版特效引用的 MOD 武器会随 FleetCommand 一同变化
- 与 [ASB](https://steamcommunity.com/sharedfiles/filedetails/?id=1468136930) 系特效 MOD 二选一

### 4.1 武器弹道特效（星战风格）

视觉参考：**星球大战太空战**——激光短点、涡轮激光粗光束、质子鱼雷红光球、离子炮蓝闪电。

| 武器类型 | 星战原型 | 视觉特征 |
|----------|----------|----------|
| **激光短点** | X翼/TIE 激光炮 | 绿/红短促光点弹，高速连射，辉光弹头 |
| **涡轮激光** | 歼星舰主炮 | 粗大绿/红光束，贯穿感，大辉光 |
| **超级激光** | 死星级武器 | 超粗蓝色光束，毁灭性 |
| **离子炮** | 离子炮 | 蓝色电弧，分叉闪电，瘫痪护盾 |
| **质子鱼雷** | 质子鱼雷 | 红色发光球+尾焰，大爆炸 |
| **冲击导弹** | 冲击导弹 | 蓝色光球，高速小型爆炸 |
| **近防弹幕** | 点防御 | 绿/红曳光弹幕，弹壳抛出 |
| **轨道炮** | 电磁炮 | 蓝色弹丸+电磁残影 |

### 4.2 弹道参数

| 武器 | 速度 | 宽度 | 配色 | 星战特征 |
|------|------|------|------|----------|
| 战斗机激光（绿） | 45 | 0.12 | 绿 | 短光点+辉光 |
| 战斗机激光（红） | 45 | 0.12 | 红 | 短光点+辉光 |
| 涡轮激光（绿） | 35 | 0.6 | 绿 | 粗光束+大辉光 |
| 涡轮激光（红） | 35 | 0.6 | 红 | 粗光束+大辉光 |
| 超级激光 | 25 | 1.2 | 蓝 | 毁灭级粗光束 |
| 离子炮 | 30 | 0.4 | 蓝 | 电弧分叉 |
| 质子鱼雷 | 10 | — | 红球 | 发光球+尾焰+大爆炸 |
| 冲击导弹 | 16 | — | 蓝球 | 高速小爆 |
| 蜂群鱼雷 | 12 | — | 橙球 | 散布弹幕 |
| 重型鱼雷 | 7 | — | 红球 | 毁灭级爆炸 |
| 近防弹幕（绿/红） | 50 | 0.07 | 绿/红 | 弹壳+散布 |
| 轨道炮 | 75 | 0.18 | 蓝 | 电磁残影 |

### 4.3 共享战斗效果（星战风格）

| 效果 | 星战原型 | 视觉 |
|------|----------|------|
| **爆炸火球** | 战机/战舰爆炸 | 橙色大火球 + 碎片 + 冲击波环（小/中/大三级） |
| **偏导护盾** | 能量护盾 | 六边形蓝光涟漪、过载紫光电弧 |
| **离子电弧** | 离子炮命中 | 蓝色闪电分叉，瘫痪视觉 |
| **引擎尾焰** | 战机/战舰推进器 | 蓝色离子尾焰（战斗机细长、主力舰粗长） |
| **命中火花** | 装甲被击中 | 黄色火花、船体穿孔内部火光 |

### 4.4 条令专属特效（星战化）

| 条令 | 星战原型 | 特效 |
|------|----------|------|
| 蜂群 | X翼蜂群突击 | 战斗机群弹幕（多发绿点散布） |
| 堡垒 | 歼星舰装甲 | 主力舰蓝色装甲辉光脉冲 |
| 狙击 | 涡轮激光聚焦 | 绿色充能收缩光束 |
| 游骑 | 千年隼掠过 | 橙色高速拖影 |
| 载机 | 弹射甲板 | 甲板气流爆发 |

### 4.5 战斗角色特效（星战化）

| 角色 | 星战原型 | 特效 |
|------|----------|------|
| 前锋 | 偏导护盾 | 蓝色护盾光环 |
| 主力 | 涡轮激光枪口 | 绿色枪口焰 |
| 支援 | 死星锁定线 | 红色瞄准激光 |
| 游击 | 掠过脱离 | 橙色脱离尾迹 |

### 4.6 技术实现

- `gfx/projectiles/fc_laser_projectiles.txt` — 激光弹道
- `gfx/projectiles/fc_missile_projectiles.txt` — 导弹弹道
- `gfx/projectiles/fc_kinetic_projectiles.txt` — 动能弹道
- `gfx/fx/fc_combat_effects.txt` — 共享爆炸/护盾/命中/条令特效
- 贴图引用 `GFX_fc_*` sprite（DDS 资源待美术制作，定义已预留）

---

## 5. AI 控制接口

### 6.1 设计目标

为 MOD 提供外部 AI 代理可调用的编程接口，实现 **读取游戏状态 + 下发战术指令** 的闭环，让 AI 能接管舰队指挥。

### 6.2 通信机制

```
AI 代理 ◄── game.log（状态读取） ── 群星 + FleetCommand MOD
AI 代理 ── 控制台 effect 命令（指令下发） ──► 群星 + FleetCommand MOD
```

- **状态导出**：月度事件自动将舰队/编组/条令/资源写入 `game.log`（`FC_AI|STATE|...` 格式）
- **指令接口**：18 个 `fc_ai_cmd_*` 控制台命令覆盖编组/巡逻/调动/条令/增援/角色
- **手动触发**：`fc_ai_cmd_dump_state` 按需导出

### 6.3 数据格式

```
FC_AI|STATE|fleets=5|alpha=2|beta=1|patrolling=2|beacons=3
FC_AI|STATE|doctrine=swarm
FC_AI|STATE|energy=1200|alloys=450
FC_AI|STATE_END
```

完整协议见 [AI_INTERFACE.md](AI_INTERFACE.md)。

---

## 6. 系统架构

### 3.1 MOD 目录结构

```
FleetCommand/
├── descriptor.mod                      # MOD 元数据
├── common/
│   ├── edicts/
│   │   └── fc_edicts.txt               # 法令：巡逻/调动/增援/战斗条令
│   ├── decisions/
│   │   └── fc_decisions.txt            # 星堡决议：信标/编组/终点标记
│   ├── scripted_effects/
│   │   └── fc_effects.txt              # 巡逻推进/批量调动/增援补船
│   ├── scripted_triggers/
│   │   └── fc_triggers.txt             # 编组判断/信标校验/缺口检测
│   ├── static_modifiers/
│   │   └── fc_modifiers.txt            # 战斗条令加成数值
│   └── on_actions/
│       └── fc_on_actions.txt           # 月度脉冲/到达事件挂接
├── events/
│   ├── fc_patrol_events.txt            # 巡逻循环事件
│   ├── fc_deployment_events.txt        # 快速调动执行事件
│   └── fc_reinforce_events.txt         # 自动增援事件
├── localisation/
│   └── simp_chinese/
│       ├── fc_names_l_simp_chinese.yml # 名称/按钮文本
│       └── fc_desc_l_simp_chinese.yml  # 描述/效果文本
└── README.md                           # 安装与使用说明
```

### 3.2 数据流

```
玩家操作（决议/法令）
    │
    ▼
设置 flag / 变量（fleet flag / star flag / country flag）
    │
    ▼
on_action 触发（月度脉冲 / 舰队到达）
    │
    ▼
事件判定（scripted_trigger 过滤）
    │
    ▼
脚本效果执行（scripted_effects：移动/补船/加 modifier）
    │
    ▼
游戏内可见结果（舰队移动 / 舰船出现 / 战斗加成生效）
```

### 3.3 命名规范

| 类型 | 前缀 | 示例 |
|------|------|------|
| 舰队 flag | `fc_group_` / `fc_patrol_` / `fc_reinforce_` | `fc_group_alpha` |
| 星系 flag | `fc_patrol_beacon` / `fc_deployment_target` | — |
| 法令 ID | `fc_edict_` | `fc_edict_swarm_doctrine` |
| 决议 ID | `fc_decision_` | `fc_decision_deploy_beacon` |
| 事件 ID | `fc.<功能>.<序号>` | `fc.patrol.1` |
| modifier | `fc_mod_` | `fc_mod_swarm` |

---

## 7. 交互流程示例

### 4.1 设定巡逻

```
1. 玩家在 A 星系星堡 → 决议「部署巡逻信标」→ A 获得信标 #1
2. 玩家在 B 星系星堡 → 决议「部署巡逻信标」→ B 获得信标 #2
3. 玩家在母港星堡 → 决议「整编舰队至 Alpha 群」→ 停泊舰队归入 Alpha
4. 玩家开帝国法令「启动巡逻协议」→ 选 Alpha 群
5. Alpha 群舰队自动在 A↔B 之间循环巡逻
```

### 4.2 多舰队快速调动

```
1. 玩家在前线星系 X → 星堡决议「设定快速调动终点」
2. 玩家开帝国法令「执行快速调动」→ 选「全部舰队」
3. 所有已编组舰队同时向 X 进发
```

### 4.3 自动增援 + 蜂群条令

```
1. 玩家开「蜂群」条令 → 全舰队获得闪避/射速加成
2. 玩家开「自动增援协议」
3. 舰队战损后月度自动补船，无需手动操作
```

---

## 8. 数值参考表

### 5.1 战斗条令 modifiers

| Modifier Key | 蜂群 | 堡垒 | 狙击 | 游骑 | 铁砧 | 载机 |
|-------------|------|------|------|------|------|------|
| `ship_evasion_mult` | +0.25 | — | — | +0.20 | — | — |
| `ship_fire_rate_mult` | +0.20 | −0.10 | — | — | — | — |
| `ship_speed_mult` | +0.15 | −0.15 | −0.10 | +0.30 | — | — |
| `ship_armor_mult` | −0.20 | +0.30 | −0.15 | — | +0.10 | — |
| `ship_shield_mult` | −0.20 | +0.30 | −0.15 | — | +0.10 | — |
| `ship_hull_mult` | −0.15 | +0.20 | — | −0.20 | — | — |
| `ship_weapon_damage_mult` | — | — | +0.20 | −0.15 | +0.10 | −0.10 |
| `ship_weapon_range_mult` | — | — | +0.25 | — | — | — |
| `ship_disengage_chance_mult` | — | — | — | +0.15 | — | — |
| `strike_craft_damage_mult` | — | — | — | — | — | +0.30 |
| `strike_craft_hp_mult` | — | — | — | — | — | +0.20 |

> 注：`—` 表示无加成/惩罚。具体 modifier key 以游戏内实际键名为准，需在测试中校准。

### 5.2 自动增援参数

| 参数 | 默认值 | 可调 |
|------|--------|------|
| 增援触发阈值 | 舰船数 < 基准 × 0.8 | 是 |
| 单次最大补船数 | 5 | 是 |
| 检查频率 | 月度 | 否 |
| 补船优先级 | 战列 > 巡洋 > 驱逐 > 护卫 | 否 |

### 5.3 巡逻参数

| 参数 | 默认值 |
|------|--------|
| 最大信标数 | 8 |
| 巡逻推进检查频率 | 到达触发 + 月度兜底 |
| 巡逻中 stance | aggressive |

---

## 9. 可复用项目参考

| 项目 | 复用点 | 链接 |
|------|--------|------|
| **SFEX 舰队脚本扩展** | `jumpdrive_order` 事件链架构（on_actions + scripted_effects + events 三层模式），巡逻循环直接套用 | [OldEnt/stellaris-fleet-extender](https://github.com/OldEnt/stellaris-fleet-extender) |
| **Scripted Trigger Undercoat** | MOD 开发基座，common/ 目录骨架与命名惯例 | [kuyan-judith/Scripted-Trigger-Undercoat](https://github.com/kuyan-judith/Scripted-Trigger-Undercoat) |
| **Advanced Policies** | 政策/法令 UI 写法参考 | [BrickWithHat/Stellaris-Advanced-Policies](https://github.com/BrickWithHat/Stellaris-Advanced-Policies) |
| **CWTools Stellaris Config** | 脚本语法实时校验（开发必备） | [cwtools/cwtools-stellaris-config](https://github.com/cwtools/cwtools-stellaris-config) |
| **stelmod-debug** | MOD 日志错误监控 | [Swords206/stelmod-debug](https://github.com/Swords206/stelmod-debug) |

---

## 10. 性能配套

### 8.1 TrueMultiThreadingStellaris 整合

FleetCommand 的多舰队巡逻、批量调动、月度导出在后期大星系增加计算负担。推荐配套 [TrueMultiThreadingStellaris](https://github.com/tom63001/TrueMultiThreadingStellaris)（STMT）多核性能插件：

| 场景 | 原版 | 启用 STMT | 提升 |
|------|------|-----------|------|
| 5000 星系存档加载 | 8m 03s | 41.6s | 11.6× |
| 1 年模拟 | 6m 12s | 1m 52s | 3.3× |

**部署**：`version.dll` + `stellaris_mt.ini` 两文件放入游戏目录。
**配置**：针对 FleetCommand 多舰队场景已调优（距离矩阵并行、AI 并行、渲染并行）。
**兼容**：STMT 零规则修改，不影响 MOD 逻辑；非目标版本自动透传回退。

详见 [PERFORMANCE.md](PERFORMANCE.md)。

---

## 11. 开发路线

| 阶段 | 内容 | 交付 |
|------|------|------|
| **v0.1 骨架** | 目录结构 + 核心脚本 + 本地化，可进游戏加载 | 本次交付 |
| **v0.2 巡逻** | 巡逻循环跑通，信标部署/撤销正常 | 测试版 |
| **v0.3 调动 + 编组** | 批量调动、编组标记可用 | 测试版 |
| **v0.4 增援 + 条令** | 自动增援、6 种战斗条令数值调优 | 功能完整 |
| **v1.0** | 平衡测试、文档、Steam 创意工坊发布 | 正式版 |

---

## 12. 已知限制与风险

| 风险 | 应对 |
|------|------|
| 原版无自定义 UI 窗口，交互依赖决议/法令 | 设计上规避 GUI 依赖；未来可加 interface/ 扩展 |
| `move_to` 效果在不同版本行为可能变化 | 用 `set_location` 兜底，README 标注版本 |
| `create_ship` 需要设计名，玩家自定义设计无法自动匹配 | 补充标准舰型，README 说明 |
| 数值平衡未经实战验证 | v0.2 起持续调优，条令数值集中在一处便于调整 |
| `on_fleet_entered_system` 等 on_action 名称因版本而异 | 月度脉冲兜底方案保证巡逻不中断 |

---

*文档结束*
