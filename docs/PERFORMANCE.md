# FleetCommand 性能配套：TrueMultiThreadingStellaris

> 多核性能插件整合指南 | 配合 FleetCommand MOD 使用
> 插件仓库：[tom63001/TrueMultiThreadingStellaris](https://github.com/tom63001/TrueMultiThreadingStellaris)

---

## 1. 为什么需要

FleetCommand 的多舰队巡逻、批量调动、月度状态导出会在后期大星系增加计算负担。`TrueMultiThreadingStellaris`（下称 **STMT**）通过 DLL 注入实现游戏引擎多核并行，实测：

| 场景 | 原版 | 启用 STMT | 提升 |
|------|------|-----------|------|
| 5000 星系存档加载 | 8m 03s | 41.6s | **11.6×** |
| 1 年模拟（360 天） | 6m 12s | 1m 52s | **3.3×** |
| 每日模拟耗时 | 1032ms | 310ms | **3.3×** |

**与 FleetCommand 的协同**：
- 多舰队同时巡逻/调动 → STMT 并行调度减少卡顿
- 月度 AI 状态导出 → 分配器优化降低 log 写入开销
- 后期大编队战斗 → 弹道特效渲染并行化

---

## 2. 安装步骤

### 2.1 下载 STMT

从 [Releases](https://github.com/tom63001/TrueMultiThreadingStellaris/releases/latest) 下载最新版，获取两个文件：
- `stellaris_mt.dll`
- `stellaris_mt.ini.example`

### 2.2 部署到游戏目录

```
<Steam>\steamapps\common\Stellaris\
├── stellaris.exe
├── version.dll          ← 把 stellaris_mt.dll 重命名为此名
├── stellaris_mt.ini     ← 把 ini 配置放在此处
└── ...
```

**关键**：DLL 必须命名为 `version.dll`（Windows DLL 劫持机制），INI 命名为 `stellaris_mt.ini`。

### 2.3 使用 FleetCommand 推荐配置

将下方配置保存为 `stellaris_mt.ini`（覆盖默认配置）：

```ini
# ============================================
# FleetCommand 推荐配置
# 适用于：FleetCommand MOD + 多舰队指挥场景
# 基于：STMT Single-CCD AMD X3D 默认预设
# ============================================

# ---- 核心并行阶段 ----
[core_stage3a]
MTS_OPT_DISTMATRIX = 1     # 距离矩阵并行（多舰队调度加速）
MTS_OPT_ALLOCATOR  = 1     # mimalloc 内存分配器（降低碎片）
MTS_OPT_WAKEFIX    = 1     # 消除唤醒风暴（大量舰队事件）
MTS_OPT_TASKSLAB   = 1     # 任务回收（巡逻循环事件密集）
MTS_OPT_AFFINITY   = 1     # CPU 亲和性（X3D 单 CCD 固定）
MTS_OPT_ZEN_SPIN   = 1     # Zen 平台自旋优化

[core_stage3b]
MTS_OPT_MICRO      = 1     # 微操并行（舰队指令批量执行）
MTS_OPT_DAILY      = 1     # 日度计算并行（月度导出不阻塞）

[core_stage4]
MTS_OPT_AI_PARALLEL = 1    # AI 决策并行（AI 对手不拖慢玩家）

[core_stage5]
MTS_OPT_DISTMATRIX_S5 = 1  # 距离矩阵 Stage5 优化

# ---- 渲染 ----
[core_stage6]
MTS_OPT_RENDER_PARALLEL = 1  # 弹道/特效渲染并行（战斗美化不掉帧）

# ---- 未识别版本安全回退 ----
# STMT 遇到非目标版本自动零开销透传，无需手动关闭
```

---

## 3. 验证安装

### 3.1 启动检查

启动 Stellaris 后，查看日志：
```
Documents\Paradox Interactive\Stellaris\logs\game.log
```

出现 `stellaris_mt: initialized` 表示插件加载成功。

### 3.2 与 FleetCommand 联动验证

1. 启用 FleetCommand MOD
2. 开启 AI 状态导出：`effect fc_ai_cmd_dump_state = yes`
3. 检查 `game.log` 中 `FC_AI|STATE|` 行正常输出
4. 同时 `stellaris_mt` 日志无报错

### 3.3 性能对比

| 测试项 | 仅 FleetCommand | FleetCommand + STMT |
|--------|-----------------|---------------------|
| 10 舰队同时巡逻 | 基准 | 预期 2–3× 流畅 |
| 月度状态导出 | 基准 | 预期降低卡顿 |
| 大编队战斗特效 | 基准 | 预期帧率提升 |

---

## 4. 版本兼容性

| 组件 | 支持版本 | 备注 |
|------|----------|------|
| FleetCommand MOD | 3.14+ | `supported_version="3.14.*"` |
| STMT 插件 | v3.14.1592653 / v4.6.2 | 自动检测版本 |
| 联动状态 | ✅ 兼容 | STMT 零规则修改，不影响 MOD 逻辑 |

**注意**：STMT 仅支持 Windows x64。遇到游戏更新导致 checksum 变化时，STMT 自动回退为透传代理（零开销），不会崩溃。

---

## 5. 故障排查

| 现象 | 原因 | 解决 |
|------|------|------|
| 游戏启动崩溃 | DLL 命名错误 | 确认命名为 `version.dll` |
| 插件未生效 | INI 路径错误 | `stellaris_mt.ini` 必须在 `stellaris.exe` 同级 |
| 性能无提升 | 未识别版本 | 检查游戏版本是否为 3.14/4.6.2 |
| 与 MOD 冲突 | 极少见 | STMT 不修改游戏文件，先排查 MOD 冲突 |

---

## 6. 参考

- [STMT 仓库](https://github.com/tom63001/TrueMultiThreadingStellaris)
- [STMT 架构文档](https://github.com/tom63001/TrueMultiThreadingStellaris/tree/main/.github/KnowledgeBase)
- [FleetCommand AI 接口](AI_INTERFACE.md)

---

*性能配套指南 v0.1 — FleetCommand 项目*
