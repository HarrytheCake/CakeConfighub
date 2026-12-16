package io.github.harrythecake.cakeconfighub;

import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

class SdlKeyTest {
	@Test
	void onlyRoundTrippingBindingsWithinSdlBoundsCanBeApplied() {
		for (String name : List.of("key.keyboard.unknown", "key.keyboard.4", "key.keyboard.international1",
				"key.keyboard.media.play.pause", "key.mouse.left", "key.mouse.9")) {
			assertEquals(name, SharedKeyAccess.resolveKey(name).getName());
		}
		for (String name : List.of("key.keyboard.-1", "key.keyboard.512", "key.keyboard.9999", "key.keyboard",
				"key.keyboard.04", "key.mouse.0", "key.mouse.256", "key.keyboard.invalid")) {
			assertNull(SharedKeyAccess.resolveKey(name), name);
		}
	}
}
