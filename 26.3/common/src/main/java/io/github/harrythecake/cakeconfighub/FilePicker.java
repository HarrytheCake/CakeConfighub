package io.github.harrythecake.cakeconfighub;

import net.minecraft.client.Minecraft;
import org.lwjgl.sdl.SDL_DialogFileCallback;
import org.lwjgl.system.MemoryUtil;

import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;

import static org.lwjgl.sdl.SDLDialog.*;
import static org.lwjgl.sdl.SDLProperties.*;

/** SDL must open dialogs on the main thread, but can answer from any thread. */
final class FilePicker {
	private static final ConcurrentHashMap<Long, Consumer<String>> PENDING = new ConcurrentHashMap<>();
	// Keep one native callback alive for the client lifetime. The properties id identifies the dialog.
	private static final SDL_DialogFileCallback CALLBACK = SDL_DialogFileCallback.create((id, files, filter) -> {
		Consumer<String> done = PENDING.remove(id);
		if (done != null) {
			// SDL owns the null-terminated list: copy the first path before returning (null on cancel/error).
			done.accept(files == 0 ? null : MemoryUtil.memUTF8Safe(MemoryUtil.memGetAddress(files)));
		}
	});

	private FilePicker() {
	}

	static void show(Minecraft mc, int type, String title, String start, Consumer<String> then) {
		int props = SDL_CreateProperties();
		if (props == 0) {
			then.accept(null);
			return;
		}
		long id = Integer.toUnsignedLong(props);
		// execute() may run inline. Never run a screen action on SDL's native callback stack.
		PENDING.put(id, path -> mc.schedule(() -> {
			SDL_DestroyProperties(props);
			then.accept(path);
		}));
		try {
			SDL_SetPointerProperty(props, SDL_PROP_FILE_DIALOG_WINDOW_POINTER, mc.getWindow().handle());
			SDL_SetStringProperty(props, SDL_PROP_FILE_DIALOG_TITLE_STRING, title);
			if (start != null && !start.isBlank()) {
				SDL_SetStringProperty(props, SDL_PROP_FILE_DIALOG_LOCATION_STRING, start);
			}
			SDL_ShowFileDialogWithProperties(type, CALLBACK, id, props);
		} catch (RuntimeException | LinkageError e) {
			CakeConfighub.LOGGER.warn("CakeConfighub: the file window failed", e);
			Consumer<String> done = PENDING.remove(id);
			if (done != null) {
				done.accept(null);
			}
		}
	}
}
