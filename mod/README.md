# FleetCommand MOD 安装说明

## 安装步骤

1. 找到群星 mods 目录：
   ```
   Documents\Paradox Interactive\Stellaris\mod\
   ```
2. 将本 `mod/` 文件夹整个复制到 mods 目录，重命名为 `FleetCommand`：
   ```
   mod\FleetCommand\descriptor.mod
   mod\FleetCommand\common\...
   mod\FleetCommand\events\...
   ```
3. 在 mods 目录下新建文本文件 `FleetCommand.mod`，内容为：
   ```
   name="Fleet Command: Rapid Deployment & Patrol"
   path="mod/FleetCommand"
   tags={
       "Gameplay"
       "Fleets"
   }
   supported_version="3.14.*"
   ```
4. 启动游戏，在启动器中启用 **Fleet Command** MOD

## 版本兼容

- `supported_version="3.14.*"` 适用于 3.14 系列
- 如游戏版本更新，修改上述两处 `supported_version` 即可

## 校验

- 建议配合 [CWTools](https://github.com/cwtools/cwtools-stellaris-config) 做脚本语法校验
- 游戏内日志：`Documents\Paradox Interactive\Stellaris\logs\error.log`
- 启动后检查 `error.log` 是否有 `fc_` 相关报错

## 本地化编码

`localisation/simp_chinese/*.yml` 文件必须为 **UTF-8 with BOM** 编码，否则中文显示为乱码。
