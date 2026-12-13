# 群星 MOD 开发资源汇总

> FleetCommand 项目参考文档 | 持续更新

---

## 1. 官方文档

| 资源 | 地址 | 说明 |
|------|------|------|
| **Paradox Wikis — Modding** | https://stellaris.paradoxwikis.com/Modding | **最核心的官方文档**。覆盖脚本语法、触发器/效果/修饰符、事件、图形、本地化、地图编辑、DLC 标签。新版本 Wiki 可能需登录访问 |
| **Paradox 论坛 — Modding 区** | https://forum.paradoxplaza.com/forum/forums/stellaris-modding.793/ | 官方 modding 论坛。开发日志、版本变更公告、答疑（需账号登录） |
| **游戏本体文件** | `steamapps/common/Stellaris/` | **终极参考**。`common/`、`events/`、`gfx/`、`interface/`、`localisation/` 全是官方脚本实例，照抄结构最可靠 |
| **Paradox Wikis — Modding/Events** | https://stellaris.paradoxwikis.com/Modding/Events | 事件系统专项文档 |
| **Paradox Wikis — Modding/Trigger** | https://stellaris.paradoxwikis.com/Modding/Trigger | 触发器完整列表 |
| **Paradox Wikis — Modding/Effect** | https://stellaris.paradoxwikis.com/Modding/Effect | 效果完整列表 |
| **Paradox Wikis — Modding/Modifier** | https://stellaris.paradoxwikis.com/Modding/Modifier | 修饰符完整列表 |
| **Paradox Wikis — Modding/GUI** | https://stellaris.paradoxwikis.com/Modding/GUI | GUI/界面脚本文档 |
| **Paradox Wikis — Modding/Graphics** | https://stellaris.paradoxwikis.com/Modding/Graphics | 图形/特效/精灵文档 |

---

## 2. 社区工具链

### 脚本校验（开发必备）

| 工具 | 地址 | 星标 | 说明 |
|------|------|------|------|
| **CWTools** | [cwtools/cwtools](https://github.com/cwtools/cwtools) | 156★ | Paradox 脚本语言服务器。实时语法校验、补全、跳转定义。VS Code 插件 |
| **CWTools Stellaris Config** | [cwtools/cwtools-stellaris-config](https://github.com/cwtools/cwtools-stellaris-config) | 33★ | CWTools 群星专用配置文件 |
| **Paradox Language Support** | [DragonKnightOfBreeze/Paradox-Language-Support](https://github.com/DragonKnightOfBreeze/Paradox-Language-Support) | 77★ | IntelliJ IDEA 插件，支持补全/校验/文档 |

### 速查 / 参考

| 工具 | 地址 | 星标 | 说明 |
|------|------|------|------|
| **Triggers/Modifiers/Effects List** | [OldEnt/stellaris-triggers-modifiers-effects-list](https://github.com/OldEnt/stellaris-triggers-modifiers-effects-list) | 88★ | **全版本**触发器/效果/修饰符速查表，覆盖多个游戏版本，比 Wiki 更全 |
| **Stellaris Tech Tree** | [turanar/stellaris-tech-tree](https://github.com/turanar/stellaris-tech-tree) | 104★ | 科技树可视化 |
| **Stellaris Galaxy Forge** | [IanHeinrich/stellaris-galaxy-forge](https://github.com/IanHeinrich/stellaris-galaxy-forge) | 35★ | 星系地图编辑器 |

### 调试 / 管理

| 工具 | 地址 | 星标 | 说明 |
|------|------|------|------|
| **stelmod-debug** | [Swords206/stelmod-debug](https://github.com/Swords206/stelmod-debug) | 2★ | MOD 日志实时错误监控 |
| **SCModManager** | [WojciechKrysiak/SCModManager](https://github.com/WojciechKrysiak/SCModManager) | 62★ | MOD 冲突检测管理器 |
| **Irony Mod Manager** | [bcssov/IronyModManager](https://github.com/bcssov/IronyModManager) | 534★ | Paradox 游戏通用 MOD 管理器 |
| **PDX Unlimiter** | [crschnick/pdx_unlimiter](https://github.com/crschnick/pdx_unlimiter) | 449★ | 存档管理/编辑工具箱 |

---

## 3. 社区参考项目

### 舰队 / 战斗

| 项目 | 地址 | 说明 |
|------|------|------|
| SFEX 舰队脚本扩展 | [OldEnt/stellaris-fleet-extender](https://github.com/OldEnt/stellaris-fleet-extender) | 跳跃指令/勘察/建造指令事件链架构 |
| Extra Ship Components | [Solovyev-Pavel/nh_esc_next](https://github.com/Solovyev-Pavel/nh_esc_next) | 大型舰船组件 MOD |
| 原版特效美化 | [Steam #3578650189](https://steamcommunity.com/sharedfiles/filedetails/?id=3578650189) | 降亮度特效美化思路（参考） |
| ASB 武器特效 | [Steam #1468136930](https://steamcommunity.com/sharedfiles/filedetails/?id=1468136930) | 另一款武器特效 MOD |

### 基座 / 框架

| 项目 | 地址 | 说明 |
|------|------|------|
| Scripted Trigger Undercoat | [kuyan-judith/Scripted-Trigger-Undercoat](https://github.com/kuyan-judith/Scripted-Trigger-Undercoat) | MOD 开发基座，common/ 骨架 |
| Advanced Policies | [BrickWithHat/Stellaris-Advanced-Policies](https://github.com/BrickWithHat/Stellaris-Advanced-Policies) | 政策/法令写法参考 |
| 群星汉化 | [cloudwu/stellaris_cn](https://github.com/cloudwu/stellaris_cn) | 中文本地化参考（404★） |

### 性能

| 项目 | 地址 | 说明 |
|------|------|------|
| TrueMultiThreadingStellaris | [tom63001/TrueMultiThreadingStellaris](https://github.com/tom63001/TrueMultiThreadingStellaris) | 多核性能插件（详见 [PERFORMANCE.md](PERFORMANCE.md)） |

---

## 4. 社区交流

| 渠道 | 说明 |
|------|------|
| **Stellaris Modding Den Discord** | 最活跃的 modding 社区，CWTools 作者在此 |
| **r/StellarisMods** | Reddit modding 社区 |
| **Paradox Forums — Modding** | 官方论坛 modding 板块 |

---

## 5. 开发工作流建议

```
1. 查效果/触发器 → OldEnt/effects-list（比 Wiki 快）
2. 写脚本 → VS Code + CWTools 插件（实时校验）
3. 查官方写法 → 游戏 common/ 目录抄结构
4. 测试 → error.log + stelmod-debug
5. 疑难 → Modding Den Discord 提问
```

---

## 6. FleetCommand 项目文档

| 文档 | 说明 |
|------|------|
| [设计文档](FleetCommand_设计文档.md) | 功能设计、系统架构、数值参考 |
| [AI 接口协议](AI_INTERFACE.md) | AI 代理控制接口 |
| [性能配套](PERFORMANCE.md) | 多核插件整合指南 |

---

*资源汇总 v0.1 | 2026-12-13*
