# CakeConfighub

One screen for the UI and HUD options of many mods. CakeConfighub writes each value straight into that mod's own config file, changing only that value (comments, order and every other setting stay as they are), and asks the mod to use it at once where the mod allows it. Modpacks can also ship their own default values, which are applied at startup only while the player hasn't changed them.

Part of the **Cake series**, HarrytheCake's client mods; it works in any modpack. Client only. Fabric supports Minecraft 1.20.1, 1.20.4, 1.21.1, 1.21.11 and 26.1.2; NeoForge supports 1.20.4, 1.21.1 and 26.1.2; Forge supports 1.20.1. Needs no other mod. Apache-2.0.

## For players

Download **one** jar for your loader and Minecraft version from [GitHub Releases](https://github.com/HarrytheCake/CakeConfighub/releases), put it in the client's `mods/` folder and start the game. The short `cakeconfighub-<version>.jar` is a second copy of the Fabric 1.20.4 build. On Fabric, install Mod Menu for the Configure button or Fabric API for the key binding and commands.

Open it from:

- **Mod Menu** (Fabric): CakeConfighub → Configure.
- **The mod list** (Forge or NeoForge): CakeConfighub → Config.
- **A key**: "Open CakeConfighub" in Controls (not bound by default).
- **`/cakeconfighub`** in chat (Fabric with Fabric API; Forge 1.20.1; NeoForge 1.21.1 and 26.1.2). It runs on your side and is never sent to the server. `/cakeconfighub reload` reads the config maps again, `/cakeconfighub help` lists the commands.

The first screen lists every installed mod CakeConfighub knows. A greyed-out mod has a version CakeConfighub doesn't know yet, or hasn't written its config file yet (start the game once, or save that mod's own settings once). On a mod's page:

- Change what you like, then **Save**. CakeConfighub then tells you whether the mod uses the new settings now or after a restart.
- **Reset** sets one option back to the pack's default (a gold ◆ marks options the pack manages) or else to the mod's default. **Reset this mod** drops every change on the page. A yellow * marks unsaved changes.
- Every mod keeps its own settings screen and file. CakeConfighub never creates a missing file and leaves a file it can't read alone.

### Shared settings

Open **Shared settings** to keep selected options and key bindings in a named profile on this PC. Each instance joins separately. **Use** applies the profile here; **Put** starts with this instance’s settings. CakeConfighub backs up the affected files before you join.

On the redesigned screens, choose **Profiles → From another instance…** to review settings from another installation and make a new profile without writing to that installation. Untick an option to keep it in this instance. **This PC** shares it between instances here but keeps it separate from other computers. The redesigned screens shipped on 1.20.4 in 0.2.0; the ports to the other versions are in development.

### Cloud (from 0.2.0)

**Off by default in 0.2.0.** Unless enabled in `config/cakeconfighub/cloud.json5`, there is no Cloud tab, no cloud command and no network access.

The **Cloud** tab on the Shared settings page keeps up to a few of your profiles on a CakeCloud server, so your other PCs can get them. It only talks to the server when you press something: Sign in, Sync now, Web page, Sign out or Delete account. Nothing syncs on its own, at start or when you join a world.

- **Sign in with Minecraft** works the way joining a server does: your Minecraft login goes to Mojang only, never to the CakeCloud server. A self-hosted server's owner can give you a **pairing code** instead.
- Tick the profiles to keep on the server, then press **Sync now**. It is also on the Settings tab while you are signed in. When every slot is taken, pick which slot a profile replaces.
- Your sign-in stays on this PC (`%APPDATA%/.cake/cloud`), even if you moved your Cake folder into a synced folder.
- From chat: `/cakeconfighub cloud` (status), `cloud sync`, `cloud slots`, `cloud signin`, `cloud pair <code>`, `cloud signout`, `cloud delete` (asks first). `/cakeconfighub help` lists them all.

The CakeCloud server is a separate program anyone may run ([CakeCloud](https://github.com/HarrytheCake/CakeCloud)). The old CakeCloud mod is no longer needed: remove its jar, since CakeConfighub refuses to load next to it.

## For pack makers

**Turning the cloud off:** ship `config/cakeconfighub/cloud.json5` containing `{ enabled: false }`. The Cloud tab and the `/cakeconfighub cloud` commands are then gone, and CakeConfighub makes no network calls at all. Ship it as a file the pack replaces when it changes. A file CakeConfighub can't read also counts as off.

**Pack defaults** (Fabric for now): put `config/cakeconfighub/pack-defaults.json5` in the pack. Per config map id, per option key: the value you want, and the values you shipped before in `history`:

```json5
{
  format: 1,
  "zoomify": { "initialZoom": { value: 6, history: [4] } },
  "sodium": { "quality.weather_quality": { value: "FAST", history: ["DEFAULT"] } },
  "minecraft": { "renderClouds": { value: "\"false\"" } },
}
```

At each start, before other mods read their configs, CakeConfighub writes your value where the option is **untouched**: missing from the file, or equal to the value CakeConfighub wrote last time, your current value or one in `history`. Anything else is the player's choice and is kept, silently. What CakeConfighub wrote is remembered per player in `config/cakeconfighub/pack-defaults-applied.json5`: never ship that file. Ship `pack-defaults.json5` as a file the pack replaces when it changes. Problems (unknown option, value out of range) go to the log as `CakeConfighub pack defaults: …`.

**Adding or overriding maps:** put `<map id>.json5` into `config/cakeconfighub/configmaps/`; a map there replaces any map with the same id from a mod's jar. `/cakeconfighub reload` reads every map again and tells you how many it read and how many problems it found (details in the log); pack defaults still apply only at startup.

Maps for these mods come in the Fabric/NeoForge 1.20.4 jars: Minecraft (options.txt, UI options only, never key bindings), AppleSkin, AsteorBar, the Unofficial Monumenta Mod, Zoomify, Better Ping Display, Item Highlighter, TslatEntityStatus, Shulker Box Tooltip, BetterF3; and, for pack defaults only (not on the screen), Sodium, Sodium Extra, LambDynamicLights, Entity Model Features, Entity Texture Features.

## For mod developers

**Ship a map for your mod** in your own jar, `assets/<your mod id>/configmaps/<your mod id>.json5` (it replaces CakeConfighub's copy, if there is one):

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

## License

Apache-2.0 (see [LICENSE](LICENSE) and [NOTICE](NOTICE)); versions up to and including 0.1.1 were released under MIT and stay under it. Part of the Cake series. Most code was written with Claude (AI).
