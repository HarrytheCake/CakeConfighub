# CakeConfighub

[![Build and tests on main](https://github.com/HarrytheCake/CakeConfighub/actions/workflows/build.yml/badge.svg?branch=main&event=push)](https://github.com/HarrytheCake/CakeConfighub/actions/workflows/build.yml) · [Downloads](https://github.com/HarrytheCake/CakeConfighub/releases) · [Report a problem](https://github.com/HarrytheCake/CakeConfighub/issues) · **English** · [简体中文](README.zh-CN.md)

Change HUD and interface settings for multiple mods on one screen. Share a profile between installations, or keep individual settings on this PC. CakeConfighub edits only the values you choose in each mod’s own file, preserving comments, order and unrelated settings.

## Install on the client

1. Choose **one jar** from [GitHub Releases](https://github.com/HarrytheCake/CakeConfighub/releases) matching both your Minecraft version and loader. For example, `cakeconfighub-fabric-1.20.4-0.3.0.jar` is for Fabric on 1.20.4. The short `cakeconfighub-0.3.0.jar` is the same file. Don’t install both.
2. Put it in your client’s `mods/` folder. No server installation is needed. On Fabric, add **Fabric API** for the key binding and commands, and **Mod Menu** for the Configure button. Both are optional for pack defaults.
3. Start Minecraft. In **Mod Menu** (Fabric) or **Mods** (Forge and NeoForge), select **CakeConfighub → Configure / Config**. You should see a list of mods with settings available to edit.

## Bring your settings along

A **profile** keeps your key bindings, options and mods' settings on this PC, so every instance can use them. CakeConfighub offers it in chat about two seconds after you join a world or server. Only you see the line. Nothing is sent to the server.

### First time: make your first profile

![The welcome line in chat with [Set up…] highlighted, and /cakeconfighub welcome typed in the chat box. Both open the welcome screen, where you find settings from another instance or make a profile from this one.](docs/images/first-time.png)

1. Click **[Set up…]**, or type `/cakeconfighub welcome`.
2. On the welcome screen, pick **Find settings from my other instances…** to copy settings from another installation (it is only read), or **Make a profile from this instance's settings**.

### Every other instance: use your favorite profile

![The shared settings line in chat with [Use favorite profile My settings] highlighted.](docs/images/favorite-profile.png)

In another instance or modpack on the same PC, click **[Use favorite profile …]**. CakeConfighub backs up the files it touches, then your key bindings and options apply at once. **[Choose a profile…]** picks a different one; **[Don't show again]** stops asking in this instance. The last profile you made or joined is your favorite.

The chat lines need client commands: on Fabric, install Fabric API. On Forge 1.20.1, type `/cakeconfighub welcome`; a clicked button fills in its command for you to send with Enter. On NeoForge 1.20.4, open CakeConfighub from the mod list, then **Shared settings…**.

## Compatibility and status

Use the **GitHub** column to pick a download. **Development targets** are the builds requested by this checkout, not a release or a game-test result. Pausing a version leaves its old downloads available.

<!-- AUTO:compatibility:start -->

| Minecraft | Java | [GitHub 0.3.0](https://github.com/HarrytheCake/CakeConfighub/releases/tag/v0.3.0) | Development targets |
| --- | ---: | --- | --- |
| 26.4 | 25 | Fabric, NeoForge | Fabric, NeoForge |
| 26.3 | 25 | Fabric, NeoForge | Fabric, NeoForge |
| 26.2 | 25 | Fabric, NeoForge | Fabric, NeoForge |
| 26.1.2 | 25 | Fabric, NeoForge | Fabric, NeoForge |
| 1.21.1 | 21 | Fabric, NeoForge | Fabric, NeoForge |
| 1.20.4 | 17 | Fabric, NeoForge | Fabric, NeoForge |
| 1.20.1 | 17 | Fabric, Forge | Fabric, Forge |

<!-- AUTO:compatibility:end -->

**Minecraft 1.21.11 is paused.** The last [Fabric 1.21.11 build is in 0.2.0](https://github.com/HarrytheCake/CakeConfighub/releases/tag/v0.2.0).

The badge tracks builds and unit tests on `main`. The redesigned screens passed a [Fabric 1.20.4 dev-client UI check](AGENTS.md#targets). The 0.3.0 release jars haven’t been verified in game yet.

**26.2–26.4 builds:** These include Minecraft settings and key bindings. They can load maps supplied by mods and packs, but don’t bundle third-party maps from older versions. For 26.4, the build uses a NeoForge beta and a Mod Menu release candidate.

## For players

You can also bind **Open CakeConfighub** in Controls (unbound by default). Where client commands are available, `/cakeconfighub` opens the screen, `/cakeconfighub reload` reads the config maps again and `/cakeconfighub help` lists the commands. **NeoForge 1.20.4 has no client commands**: use the mod list instead. On Forge 1.20.1, chat buttons fill in a command for you to review before pressing Enter.

The first screen lists every installed mod CakeConfighub knows. A greyed-out mod has a version CakeConfighub doesn't know yet, or hasn't written its config file yet (start the game once, or save that mod's own settings once). On a mod's page:

- Change what you like, then **Save**. CakeConfighub then tells you whether the mod uses the new settings now or after a restart.
- **Reset** sets one option back to the pack's default (a gold ◆ marks options the pack manages) or else to the mod's default. **Reset this mod** drops every change on the page. A yellow * marks unsaved changes.
- Every mod keeps its own settings screen and file. CakeConfighub never creates a missing file and leaves a file it can't read alone.

### Shared settings

Open **Shared settings** to keep selected options and key bindings in a named profile on this PC. Each instance joins separately. **Use** applies the profile here; **Put** starts with this instance’s settings. CakeConfighub backs up the affected files before you join.

On the redesigned screens, choose **Profiles → From another instance…** to review settings from another installation and make a new profile without writing to that installation. Untick an option to keep it in this instance. **This PC** shares it between instances here but keeps it separate from other computers. The redesigned screens are available on all 0.3.0 targets.

### Local profiles and CakeCloud

**0.3.0 release jars are offline.** Local profiles, import, export and backups work without a server. The experimental CakeCloud connection and developer self-tests are excluded from the jars. Neither a configuration file nor a JVM flag can turn them on in those builds. Upgrading does not delete your saved cloud settings.

**0.2.0 only:** CakeCloud is off by default. When explicitly enabled, it syncs only on request. The [CakeCloud server](https://github.com/HarrytheCake/CakeCloud) is a separate program. Do not install the old CakeCloud client mod alongside CakeConfighub.

## For pack makers

For packs still on 0.2.0, `config/cakeconfighub/cloud.json5` with `{ enabled: false }` disables CakeCloud. No switch is needed in 0.3.0.

**Pack defaults:** put `config/cakeconfighub/pack-defaults.json5` in the pack. Per config map id, per option key: the value you want, and the values you shipped before in `history`:

```json5
{
  format: 1,
  "zoomify": { "initialZoom": { value: 6, history: [4] } },
  "sodium": { "quality.weather_quality": { value: "FAST", history: ["DEFAULT"] } },
  "minecraft": { "renderClouds": { value: "\"false\"" } },
}
```

At startup, CakeConfighub writes your value where the option is **untouched**: missing from the file, or equal to the value CakeConfighub wrote last time, your current value or one in `history`. Anything else is the player's choice and is kept, silently. What CakeConfighub wrote is remembered per player in `config/cakeconfighub/pack-defaults-applied.json5`: never ship that file. Ship `pack-defaults.json5` as a file the pack replaces when it changes. Problems (unknown option, value out of range) go to the log as `CakeConfighub pack defaults: …`.

**Adding or overriding maps:** put `<map id>.json5` into `config/cakeconfighub/configmaps/`; a map there replaces any map with the same id from a mod's jar. On clients with commands enabled, `/cakeconfighub reload` reads every map again and reports any problems in the log. Otherwise, restart the game. Pack defaults apply only at startup. On Forge and NeoForge, a mod that already read its file may need another restart to pick up a changed default.

Maps for these mods come in the Fabric/NeoForge 1.20.4 jars: Minecraft (options.txt, UI options only, never key bindings), AppleSkin, AsteorBar, the Unofficial Monumenta Mod, Zoomify, Better Ping Display, Item Highlighter, TslatEntityStatus, Shulker Box Tooltip, BetterF3; and, for pack defaults only (not on the screen), Sodium, Sodium Extra, LambDynamicLights, Entity Model Features, Entity Texture Features.

The 1.20.1, 1.20.4, 1.21.1 and 26.1.2 jars also hold the community maps for popular mods from [CakeConfighub-Maps](https://github.com/HarrytheCake/CakeConfighub-Maps). Most are for shared settings only. A map from the mod itself or from your pack wins over them. To fix or add one for everybody, open a pull request there.

## For mod developers

**Ship a map for your mod** in your own jar, `assets/<your mod id>/configmaps/<your mod id>.json5` (it replaces CakeConfighub's copy and all community maps for your mod, if there are any):

```json5
{
  format: 1,
  mod: "mymod",                   // your mod id (or a list of ids)
  versions: "*",                  // or a range like ">=2.13 <3"; other versions are greyed out and skipped
  file: "config/mymod.json5",     // relative to the game folder
  type: "json5",                  // json | json5 | toml | options (vanilla key:value) | properties
  reload: "auto",                 // auto = your reload hook if you have one; restart = always after a restart
  hub: true,                      // false = pack defaults only, not on the screen
  title: "mymod.config.title",    // a translation key or plain text
  sections: [
    { title: "HUD", options: [
      { key: "hud.enabled", type: "bool", label: "mymod.config.hud.enabled" },
      { key: "hud.scale", type: "float", min: 0.5, max: 2, step: 0.25, label: "mymod.config.hud.scale", default: 1 },
      { key: "hud.corner", type: "enum", values: ["top_left", "top_right", { value: "bottom", label: "mymod.config.bottom" }] },
      { key: "hud.colour", type: "colour", label: "mymod.config.hud.colour" },  // "#RRGGBB"; alpha: true for "#AARRGGBB"; colourAs: "int"
    ] },
  ],
}
```

Keys are paths into the file (`overlay.textScale` for nested JSON objects or TOML tables). Option types: `bool`, `int`, `float` (`min`, `max`, `step`), `enum`, `string`, `colour`. Labels are translation keys with the text itself as fallback.

**Reload hook** (so a saved change works at once), without depending on CakeConfighub: name a class in your metadata, with a `public static void cakeconfighubReloadConfig()` that reads your config file again (it runs on the render thread, right after the file was saved).

- Fabric, `fabric.mod.json`: `"custom": { "cakeconfighub:reload": "com.example.mymod.ConfigReload" }`
- NeoForge, `META-INF/neoforge.mods.toml` (1.20.4: `mods.toml`): `[modproperties.mymod]` then `"cakeconfighub:reload" = "com.example.mymod.ConfigReload"`

Or, with CakeConfighub as an optional dependency: `CakeConfighubApi.registerConfigReload("mymod", () -> MyConfig.load())`. Without a hook the player is told the change takes effect after a restart. CakeConfighub never sends a command for a reload: a client command that isn't registered would go to the server as chat.

## Languages

English, 简体中文, 繁體中文.

## Build and contribute

[HarrytheCake/CakeConfighub](https://github.com/HarrytheCake/CakeConfighub) on GitHub is the source of truth. Clone this repository alone. Set `JAVA_HOME` to JDK 25; the build uses Java 17, 21 and 25 toolchains. From the checkout root:

```sh
sh gradlew build                            # all targets and unit tests
sh gradlew build -Pcake.versions=1.20.4     # one Minecraft version and core
```

On Windows use `gradlew.bat` instead of `sh gradlew`. Look in `build/libs/` for `cakeconfighub-<loader>-<mc>-<version>.jar`. Tests against a real CakeCloud server are optional: with Go on PATH, add `-Pcakecloud_server_dir=<trusted-server-source>` pointing to the directory containing `go.mod`. This builds and runs that server locally.

Open a [pull request](https://github.com/HarrytheCake/CakeConfighub/compare) against `main` from a branch or fork. Describe the change, affected targets and checks you ran. Leave `mod_version` unchanged and keep built jars out of Git. The maintainer reviews the diff and **Build** check and can merge directly on GitHub. PR builds never publish. A merge into `main` triggers a new build and publishes a GitHub release only if `v<mod_version>` hasn't been released yet.

Gradle and release packaging use `active` in [targets.json](targets.json). Update `github` only after checking the published release assets, excluding the short alias. Preview the compatibility table with `python3 tools/compatibility.py` (Python 3.11+), then add `--write` to apply it. CI runs `--check`.

## License

Apache-2.0 (see [LICENSE](LICENSE) and [NOTICE](NOTICE)); versions up to and including 0.1.1 were released under MIT and stay under it. Part of the Cake series. Most code was written with Claude (AI).
