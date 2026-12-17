# CakeConfighub

[English](README.md) · **简体中文** · [下载](https://github.com/HarrytheCake/CakeConfighub/releases) · [反馈问题](https://github.com/HarrytheCake/CakeConfighub/issues)

在一个界面里修改多个模组的 HUD 和界面设置；把按键和设置保存在配置档案里，在别的实例中也能使用。CakeConfighub 只改你选的那一项，直接写进该模组自己的配置文件，注释、顺序和其他设置都保持原样。

## 安装（只需客户端）

1. 在 [GitHub Releases](https://github.com/HarrytheCake/CakeConfighub/releases) 里选**一个** jar，Minecraft 版本和加载器都要对上。例如 `cakeconfighub-fabric-1.20.4-0.3.0.jar` 是 Fabric 1.20.4 用的。短名的 `cakeconfighub-0.3.0.jar` 是同一个文件，不要两个都装。
2. 放进客户端的 `mods/` 文件夹，服务器不需要安装。Fabric 上请再装 **Fabric API**（按键、命令和聊天栏提示要用），想要“配置”按钮可以装 **Mod Menu**。
3. 启动游戏。在 **Mod Menu**（Fabric）或 **模组**列表（Forge、NeoForge）里选 **CakeConfighub → 配置**，就能看到可以修改设置的模组列表。

支持的版本见[英文 README 的版本表](README.md#compatibility-and-status)。

## 把你的设置带到每个实例

**配置档案**把你的按键、选项和模组设置保存在这台电脑上，每个实例都能用。进入世界或服务器大约两秒后，CakeConfighub 会在聊天栏里提示你。这行字只有你自己看得到，不会发送到服务器。

### 第一次：建立第一个配置档案

![聊天栏里的欢迎提示，[设置…] 被圈出，聊天框里输入了 /cakeconfighub welcome。两种方式都会打开欢迎界面，在那里可以从其他实例查找设置，或用本实例的设置建立配置档案。](docs/images/first-time.zh-CN.png)

1. 点击 **[设置…]**，或者输入 `/cakeconfighub welcome`。
2. 在欢迎界面选 **从我的其他实例查找设置…**（其他实例只会被读取，不会被修改），或者 **用本实例的设置建立配置档案**。

### 之后的每个实例：使用首选配置档案

![聊天栏里的共享设置提示，[使用首选配置档案 我的设置] 被圈出。](docs/images/favorite-profile.zh-CN.png)

在这台电脑上的其他实例或整合包里，点击 **[使用首选配置档案 …]**。CakeConfighub 会先备份要改动的文件，然后你的按键和选项立即生效。**[选择配置档案…]** 可以换一个配置档案；**[不再显示]** 让这个实例不再提示。你最后建立或加入的配置档案就是首选配置档案。

聊天栏提示需要客户端命令：Fabric 上请安装 Fabric API。Forge 1.20.1 上请输入 `/cakeconfighub welcome`；点击按钮会把命令填进聊天框，按 Enter 发送。NeoForge 1.20.4 没有客户端命令：从模组列表打开 CakeConfighub，再点 **共享设置…**。

## 设置界面

也可以在“控制”里给 **打开 CakeConfighub** 绑定一个按键（默认未绑定）。有客户端命令的版本上，`/cakeconfighub` 打开界面，`/cakeconfighub help` 列出所有命令。

- 第一页列出 CakeConfighub 认识的已安装模组。灰色的模组表示它的版本还不认识，或者还没有生成配置文件（先启动一次游戏，或在该模组自己的设置里保存一次）。
- 改好后点**保存**，CakeConfighub 会告诉你改动是立即生效还是重启后生效。
- **重置**把一个选项恢复为整合包的默认值（金色 ◆ 标记）或模组的默认值；**重置此模组**放弃这一页的所有改动。黄色 * 表示还没保存。
- 每个模组都保留自己的设置界面和文件。CakeConfighub 不会创建缺失的文件，读不懂的文件也不会去改。
- 0.3.0 完全离线，不会连接网络。

## 整合包作者和模组开发者

整合包默认值、自定义配置映射和重新加载钩子的说明目前只有英文：见 [README（英文）](README.md#for-pack-makers)。

## 许可证

Apache-2.0（见 [LICENSE](LICENSE) 和 [NOTICE](NOTICE)）；0.1.1 及更早的版本以 MIT 发布，仍适用 MIT。Cake 系列模组。大部分代码由 Claude（AI）编写。
