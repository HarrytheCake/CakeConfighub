package io.github.harrythecake.cakeconfighub;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.input.KeyEvent;

public final class SelfTestInput {
	private SelfTestInput() {
	}

	public static KeyEvent enter() {
		return new KeyEvent(InputConstants.KEY_RETURN, InputConstants.KEYCODE_RETURN, 0, false);
	}
}
