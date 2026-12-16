package io.github.harrythecake.cakeconfighub;

import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import org.lwjgl.sdl.SDLDialog;
import org.lwjgl.sdl.SDLProperties;
import org.lwjgl.sdl.SDL_DialogFileCallback;
import org.lwjgl.system.MemoryUtil;

/** SDL opens its own asynchronous native window. Start on the game thread; the callback can be on any thread. */
final class FilePicker {
	private static final ConcurrentHashMap<Integer, Consumer<String>> PENDING = new ConcurrentHashMap<>();
	// One native callback for the lifetime of the client, not one allocation per press.
	private static final SDL_DialogFileCallback CALLBACK = SDL_DialogFileCallback.create((data, files, filter) -> {
		// Copy the first selection before SDL releases the list. Null list = error, null first entry = cancel.
		String path = files == 0 ? null : MemoryUtil.memUTF8Safe(MemoryUtil.memGetAddress(files));
		Minecraft.getInstance().schedule(() -> finish((int) data, path));
	});

	private FilePicker() {
	}

	static void show(int kind, Component title, String start, Consumer<String> done) {
		int props = SDLProperties.SDL_CreateProperties();
		if (props == 0) {
			done.accept(null);
			return;
		}
		PENDING.put(props, done);
		try {
			SDLProperties.SDL_SetPointerProperty(props, SDLDialog.SDL_PROP_FILE_DIALOG_WINDOW_POINTER, Minecraft.getInstance().getWindow().handle());
			SDLProperties.SDL_SetStringProperty(props, SDLDialog.SDL_PROP_FILE_DIALOG_TITLE_STRING, title.getString());
			SDLProperties.SDL_SetStringProperty(props, SDLDialog.SDL_PROP_FILE_DIALOG_LOCATION_STRING, start);
			SDLDialog.SDL_ShowFileDialogWithProperties(kind, CALLBACK, props, props);
		} catch (RuntimeException | LinkageError e) {
			CakeConfighub.LOGGER.warn("CakeConfighub: the file window failed", e);
			finish(props, null);
		}
	}

	private static void finish(int props, String path) {
		Consumer<String> done = PENDING.remove(props);
		if (done != null) {
			SDLProperties.SDL_DestroyProperties(props);
			done.accept(path);
		}
	}
}
