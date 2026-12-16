package io.github.harrythecake.cakeconfighub.forge;

import io.github.harrythecake.cakeconfighub.platform.Platform;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.loading.FMLLoader;
import net.minecraftforge.fml.loading.FMLPaths;
import net.minecraftforge.fml.loading.LoadingModList;
import net.minecraftforge.forgespi.language.IModFileInfo;
import net.minecraftforge.forgespi.language.IModInfo;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;

/**
 * Forge 1.20.1. The start run (Options constructor) comes before mod construction, when {@link ModList} doesn't exist
 * yet: then the mods are read from FML's {@link LoadingModList} (found and validated, not constructed yet).
 */
public final class ForgePlatform implements Platform {
	@Override
	public String loader() {
		return "forge";
	}

	@Override
	public Path configDir() {
		return FMLPaths.CONFIGDIR.get();
	}

	@Override
	public Path gameDir() {
		return FMLPaths.GAMEDIR.get();
	}

	@Override
	public boolean isModLoaded(String modId) {
		if (ModList.get() != null) {
			return ModList.get().isLoaded(modId);
		}
		return early().map(l -> l.getModFileById(modId) != null).orElse(false);
	}

	@Override
	public List<ModAssetFolder> modAssetFolders(String sub) {
		List<ModAssetFolder> out = new ArrayList<>();
		List<IModFileInfo> files = ModList.get() != null ? ModList.get().getModFiles()
				: early().<List<IModFileInfo>>map(l -> new ArrayList<>(l.getModFiles())).orElse(List.of());
		for (IModFileInfo file : files) {
			for (IModInfo mod : file.getMods()) {
				String id = mod.getModId();
				Path p = file.getFile().findResource("assets", id, sub);
				if (Files.isDirectory(p)) {
					out.add(new ModAssetFolder(id, p));
				}
			}
		}
		out.sort(Comparator.comparing(ModAssetFolder::modId));
		return out;
	}

	@Override
	public byte[] modIcon(String modId, int size) {
		try {
			IModInfo mod = ModList.get().getModContainerById(modId).map(c -> c.getModInfo()).orElse(null);
			if (mod == null || mod.getLogoFile().isEmpty()) {
				return null;
			}
			Path p = mod.getOwningFile().getFile().findResource(mod.getLogoFile().get());
			if (!Files.isRegularFile(p) || Files.size(p) > 1024 * 1024) {
				return null;
			}
			return Files.readAllBytes(p);
		} catch (java.io.IOException | RuntimeException e) {
			return null;
		}
	}

	@Override
	public String modVersion(String modId) {
		if (ModList.get() != null) {
			return ModList.get().getModContainerById(modId).map(c -> c.getModInfo().getVersion().toString()).orElse(null);
		}
		return info(modId).map(m -> m.getVersion().toString()).orElse(null);
	}

	@Override
	public String modMetadata(String modId, String key) {
		if (ModList.get() != null) {
			return ModList.get().getModContainerById(modId).map(c -> c.getModInfo().getModProperties().get(key))
					.map(Object::toString).orElse(null);
		}
		return info(modId).map(m -> m.getModProperties().get(key)).map(Object::toString).orElse(null);
	}

	private static Optional<LoadingModList> early() {
		return Optional.ofNullable(FMLLoader.getLoadingModList());
	}

	private static Optional<IModInfo> info(String modId) {
		return early().map(l -> l.getModFileById(modId)).flatMap(f -> f.getMods().stream()
				.filter(m -> m.getModId().equals(modId)).findFirst().map(m -> (IModInfo) m));
	}
}
