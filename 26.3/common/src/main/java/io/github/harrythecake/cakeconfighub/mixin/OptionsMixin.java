package io.github.harrythecake.cakeconfighub.mixin;

import io.github.harrythecake.cakeconfighub.EarlyStart;
import net.minecraft.client.Options;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * NeoForge 26.3 still calls load()V from the Options constructor. Run once before options.txt is read;
 * mods may already have been constructed. Fabric preLaunch already ran it, so this does nothing there.
 * If the hook is unavailable, the first client tick runs the fallback ({@link EarlyStart#late}).
 */
@Mixin(Options.class)
public abstract class OptionsMixin {
	@Inject(method = "load()V", at = @At("HEAD"), require = 0)
	private void cakeconfighub$beforeLoad(CallbackInfo ci) {
		EarlyStart.run("options (before options.txt is read)");
	}
}
