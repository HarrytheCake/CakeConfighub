package io.github.harrythecake.cakeconfighub.fabric;

import com.mojang.brigadier.arguments.StringArgumentType;
import io.github.harrythecake.cakeconfighub.CommandHelp;
import io.github.harrythecake.cakeconfighub.JoinOfferClient;
import io.github.harrythecake.cakeconfighub.SharedSettingsScreen;
import io.github.harrythecake.cakeconfighub.WelcomeClient;
import io.github.harrythecake.cakeconfighub.shared.JoinOffer;
import io.github.harrythecake.cakeconfighub.shared.SharedDirs;
import io.github.harrythecake.cakeconfighub.shared.SharedSettings;
import io.github.harrythecake.cakeconfighub.shared.Welcome;
import net.fabricmc.fabric.api.client.command.v2.ClientCommands;
import net.fabricmc.fabric.api.client.command.v2.FabricClientCommandSource;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.ChatScreen;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.server.MinecraftServer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;
import java.util.Optional;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Dev-client check of the welcome offer (first-profile import M8), {@code -Dcakeconfighub.selftest=welcome} in a world
 * (smoke.py {@code --world}) with {@code -Dcakeconfighub.sharedDir=<a new, empty scratch folder>}: no profiles, so the
 * first join shows the welcome line (and not the join offer) with [Set up…] [Don't show again]. Its buttons are clicked
 * in the chat screen as a player clicks them: [Set up…] opens the Welcome screen; Find… opens the picker, whose Back
 * comes back; Set up later closes it for this start only (nothing stored); [Don't show again] stores "off" on this PC;
 * {@code welcome on} clears it; {@code welcome test} answers; bare {@code welcome} opens the screen, whose "Make a
 * profile from this instance's settings" makes and joins a profile and marks the welcome done. A trap command
 * {@code cakeconfighub} on the integrated server counts anything that reached the server (must stay 0; the trap is
 * checked locally without sending a control command). Shoots {@code screenshots/cakeconfighub-welcome-<n>.png}; ends with "cakeconfighub
 * welcome self-test done".
 */
final class WelcomeSelfTest {
	private static final Logger LOG = LoggerFactory.getLogger("cakeconfighub");
	private static final AtomicInteger leaked = new AtomicInteger();
	private static volatile boolean trapReady;
	private static boolean scratch;
	private static int ticks = -1;
	private static int failures;

	private WelcomeSelfTest() {
	}

	static void registerIfAsked() {
		if ("welcome".equals(System.getProperty("cakeconfighub.selftest"))) {
			ClientTickEvents.END_CLIENT_TICK.register(WelcomeSelfTest::tick);
			scratch = SharedSettings.cakeFolder().source() == SharedDirs.Source.PROPERTY;
		}
	}

	private static void tick(Minecraft mc) {
		if (ticks < 0) {
			if (ticks < -1 || mc.player == null || mc.getConnection() == null || mc.gui.screen() != null) {
				return;
			}
			ticks = 0;
		}
		ticks++;
		try {
			step(mc);
		} catch (RuntimeException e) {
			check(false, "no exception: " + e);
			LOG.error("cakeconfighub welcome self-test", e);
			done();
		}
	}

	private static void step(Minecraft mc) {
		switch (ticks) {
			case 5 -> trapServer(mc);
			case 60 -> {
				check(scratch, "a scratch Cake folder (-D" + SharedDirs.PROPERTY + ") " + SharedSettings.cakeFolder().root());
				if (!scratch) {
					done();
					return;
				}
				Component line = WelcomeClient.lastShown();
				List<String> cmds = line == null ? List.of() : JoinOfferClient.commands(line);
				check(WelcomeClient.checked() && line != null && cmds.equals(List.of(Welcome.OPEN_COMMAND, Welcome.OFF_COMMAND)),
						"welcome line shown at the first join with [Set up…] [Don't show again] " + cmds);
				check(line != null && JoinOfferClient.hovers(line) == 2, "both buttons have hover text");
				check(JoinOfferClient.lastShown() == null, "no join offer beside it (no profiles)");
				check(SharedSettings.device().welcome() == null, "showing it stored nothing");
				mc.gui.setScreen(new TestChatScreen());
			}
			case 64 -> {
				shot(mc, "1-chat");
				check(click(mc, WelcomeClient.lastShown(), Welcome.OPEN_COMMAND), "click [Set up…] ran");
			}
			case 80 -> {
				check(screen(mc, "WelcomeScreen"), "[Set up…] opened the Welcome screen: " + name(mc));
				check(!has(mc, "cakeconfighub.welcome.cloud"), "no CakeCloud way while not signed in");
				shot(mc, "2-screen");
				press(mc, "cakeconfighub.welcome.find");
			}
			case 84 -> check(screen(mc, "PickScreen"), "Find… opened the picker: " + name(mc));
			case 140 -> {
				shot(mc, "3-picker");
				check(has(mc, "cakeconfighub.import.pick.browse"), "the picker has Browse for another folder…");
				mc.gui.screen().onClose();
				check(screen(mc, "WelcomeScreen"), "the picker's Back came back to the Welcome screen: " + name(mc));
			}
			case 150 -> {
				press(mc, "cakeconfighub.welcome.later");
				check(mc.gui.screen() == null, "Set up later closed it: " + name(mc));
				check(Welcome.isLater() && SharedSettings.welcome().later() && SharedSettings.device().welcome() == null,
						"Set up later: not again this start, nothing stored (asks next start)");
				mc.gui.setScreen(new TestChatScreen());
			}
			case 154 -> check(click(mc, WelcomeClient.lastShown(), Welcome.OFF_COMMAND), "click [Don't show again] ran");
			case 164 -> {
				check(Welcome.OFF.equals(SharedSettings.device().welcome()) && !SharedSettings.welcome().wouldShow(),
						"[Don't show again] stored off on this PC: " + SharedSettings.device().welcome());
				mc.gui.setScreen(null);
				check(run(mc, CommandHelp.ROOT + " welcome on") > 0 && SharedSettings.device().welcome() == null, "/cakeconfighub welcome on cleared it");
				check(run(mc, CommandHelp.ROOT + " welcome test") > 0, "/cakeconfighub welcome test answered");
				run(mc, CommandHelp.ROOT + " welcome");
			}
			case 180 -> {
				check(screen(mc, "WelcomeScreen"), "/cakeconfighub welcome opened the Welcome screen: " + name(mc));
				press(mc, "cakeconfighub.welcome.here");
				check(SharedSettings.enabled() && "put".equals(SharedSettings.state().joinedAs) && exists(SharedSettings.state().profile),
						"Make a profile from this instance's settings: made \"" + SharedSettings.state().profile + "\" and joined it (put)");
				check(Welcome.DONE.equals(SharedSettings.device().welcome()), "the welcome is done on this PC: " + SharedSettings.device().welcome());
				check(mc.gui.screen() instanceof SharedSettingsScreen, "it ends on the Shared settings page: " + name(mc));
				check(!SharedSettings.welcome().wouldShow() && !SharedSettings.joinOffer().wouldShow(), "neither offer would show now");
			}
			case 190 -> {
				shot(mc, "4-made");
				mc.gui.setScreen(null);
			}
			case 220 -> {
				check(trapReady, "integrated server trap registered");
				check(leaked.get() == 0, "nothing of /cakeconfighub reached the server (" + leaked.get() + ")");
				SharedSettings.leave();
				done();
			}
			default -> {
			}
		}
	}

	private static boolean exists(String profile) {
		try {
			return SharedSettings.profileNamed(profile) != null;
		} catch (Exception e) {
			return false;
		}
	}

	private static boolean screen(Minecraft mc, String simpleName) {
		return mc.gui.screen() != null && mc.gui.screen().getClass().getSimpleName().equals(simpleName);
	}

	private static String name(Minecraft mc) {
		return mc.gui.screen() == null ? "nothing" : mc.gui.screen().getClass().getSimpleName();
	}

	private static Button button(Minecraft mc, String key) {
		if (mc.gui.screen() == null) {
			return null;
		}
		String label = Component.translatable(key).getString();
		for (GuiEventListener l : mc.gui.screen().children()) {
			if (l instanceof Button b && b.getMessage().getString().equals(label)) {
				return b;
			}
		}
		return null;
	}

	private static boolean has(Minecraft mc, String key) {
		return button(mc, key) != null;
	}

	private static void press(Minecraft mc, String key) {
		Button b = button(mc, key);
		if (b == null) {
			throw new IllegalStateException("no button " + key + " on " + name(mc));
		}
		b.onPress(new net.minecraft.client.input.KeyEvent(org.lwjgl.glfw.GLFW.GLFW_KEY_ENTER, 0, 0));
	}

	private static boolean click(Minecraft mc, Component line, String command) {
		if (line == null) {
			return false;
		}
		Style[] found = {null};
		line.visit((style, text) -> {
			ClickEvent e = style.getClickEvent();
			if (found[0] == null && e instanceof ClickEvent.RunCommand run && run.command().equals(command)) {
				found[0] = style;
			}
			return Optional.empty();
		}, Style.EMPTY);
		if (found[0] == null || !(mc.gui.screen() instanceof TestChatScreen chat) || !trapReady
				|| mc.getSingleplayerServer() == null || !FabricApiHooks.registered()) {
			return false;
		}
		chat.click(found[0].getClickEvent());
		return true;
	}

	private static final class TestChatScreen extends ChatScreen {
		TestChatScreen() {
			super("", false);
		}

		void click(ClickEvent event) {
			defaultHandleGameClickEvent(event, minecraft, null);
		}
	}

	private static void trapServer(Minecraft mc) {
		MinecraftServer server = mc.getSingleplayerServer();
		if (server == null) {
			check(false, "integrated server for the trap");
			return;
		}
		server.execute(() -> {
			var d = server.getCommands().getDispatcher();
			d.register(Commands.literal(CommandHelp.ROOT).executes(c -> leaked.incrementAndGet())
					.then(Commands.argument("rest", StringArgumentType.greedyString()).executes(c -> leaked.incrementAndGet())));
			trapReady = d.getRoot().getChild(CommandHelp.ROOT) != null;
		});
	}

	private static int run(Minecraft mc, String command) {
		try {
			return ClientCommands.getActiveDispatcher().execute(command,
					(FabricClientCommandSource) mc.getConnection().getSuggestionsProvider());
		} catch (Exception e) {
			LOG.error("cakeconfighub welcome self-test: /{} threw {}", command, e.toString());
			return -1;
		}
	}

	private static void check(boolean ok, String what) {
		if (ok) {
			LOG.info("cakeconfighub welcome self-test: {} PASS", what);
		} else {
			failures++;
			LOG.error("cakeconfighub welcome self-test: {} FAIL", what);
		}
	}

	private static void shot(Minecraft mc, String n) {
		Screenshot.grab(mc.gameDirectory, "cakeconfighub-welcome-" + mc.options.languageCode + "-" + n + ".png", mc.gameRenderer.mainRenderTarget(), 1, msg -> {
		});
	}

	private static void done() {
		if (failures == 0) {
			LOG.info("cakeconfighub welcome self-test: all PASS");
		} else {
			LOG.error("cakeconfighub welcome self-test: {} FAIL", failures);
		}
		LOG.info("cakeconfighub welcome self-test done");
		ticks = -2;  // stop
	}
}
