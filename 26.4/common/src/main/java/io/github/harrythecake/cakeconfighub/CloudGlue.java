package io.github.harrythecake.cakeconfighub;

import com.mojang.blaze3d.Blaze3D;
import io.github.harrythecake.cakeconfighub.cloud.Cloud;
import io.github.harrythecake.cakeconfighub.cloud.CloudService;
import java.net.URI;
import net.minecraft.client.Minecraft;
import net.minecraft.client.User;
import net.minecraft.client.gui.screens.ConfirmLinkScreen;
import net.minecraft.client.gui.screens.Screen;

/**
 * The game's side of the cloud (ADR 0025; {@link Cloud.Game}): answers on the render thread, the player's Minecraft
 * session for "Sign in with Minecraft" (Mojang's joinServer, what joining a server does: the access token goes to
 * Mojang only, never to the cloud server), and the account's web page after the game's own link warning.
 */
final class CloudGlue implements Cloud.Game {
	static void install() {
		Cloud.setGame(new CloudGlue());
	}

	@Override
	public void execute(Runnable r) {
		Minecraft.getInstance().execute(r);
	}

	@Override
	public CloudService.MojangSession session() {
		Minecraft mc = Minecraft.getInstance();
		User user = mc.getUser();
		if (user == null) {
			return null;
		}
		return new CloudService.MojangSession() {
			@Override
			public String username() {
				return user.getName();
			}

			@Override
			public void joinServer(String serverId) throws Exception {
				mc.services().sessionService().joinServer(user.getProfileId(), user.getAccessToken(), serverId);
			}
		};
	}

	@Override
	public void openLink(String url) {
		Minecraft mc = Minecraft.getInstance();
		Screen back = mc.gui.screen();
		URI uri = URI.create(url);
		mc.gui.setScreen(new ConfirmLinkScreen(yes -> {
			if (yes) {
				Blaze3D.openUri(uri);
			}
			mc.gui.setScreen(back);
		}, uri, true));
	}
}
