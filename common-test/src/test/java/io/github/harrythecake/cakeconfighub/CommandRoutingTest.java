package io.github.harrythecake.cakeconfighub;

import com.mojang.brigadier.CommandDispatcher;
import io.github.harrythecake.cakeconfighub.cloud.Cloud;
import io.github.harrythecake.cakeconfighub.cloud.CloudConnection;
import io.github.harrythecake.cakeconfighub.cloud.CloudException;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNotSame;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

class CommandRoutingTest {
	@Test
	void releaseCannotOptIntoTheDevelopmentTransport() {
		org.junit.jupiter.api.Assumptions.assumeFalse(BuildFeatures.DEVELOPMENT);
		String previous = System.setProperty(Cloud.PROPERTY, "true");
		try {
			assertFalse(Cloud.enabled());
			CloudException error = assertThrows(CloudException.class,
					() -> CloudConnection.open("https://example.invalid", null));
			assertSame(CloudException.Reason.NO_SERVER, error.reason);
		} finally {
			if (previous == null) {
				System.clearProperty(Cloud.PROPERTY);
			} else {
				System.setProperty(Cloud.PROPERTY, previous);
			}
		}
	}

	@Test
	void disabledCloudAndClientCommands() {
		CommandDispatcher<Object> dispatcher = new CommandDispatcher<>();
		var root = dispatcher.register(CakeConfighubCommand.build((source, line) -> {}, false));
		assertFalse(Cloud.enabled());
		assertNull(root.getChild("cloud"));
		for (String tail : List.of("help", "welcome off", "offer test", "use \"Two words\"", "restore 1")) {
			parsed(dispatcher, tail);
		}
	}

	@Test
	void malformedArgumentsStayLocalAndNeverRunTheParentAction() {
		// Forge-family handlers may forward an unconsumed suffix to the server. Parse only: never perform an action.
		CommandDispatcher<Object> dispatcher = new CommandDispatcher<>();
		var root = CakeConfighubCommand.<Object>build((source, line) -> {});
		root.then(SharedChatCommands.cloud((source, line) -> {}, true));
		dispatcher.register(root);
		for (String tail : List.of("restore 1", "cloud key new", "cloud shared", "off", "profile")) {
			assertNotSame(parsed(dispatcher, tail), parsed(dispatcher, tail + " unexpected input"), tail);
		}
		parsed(dispatcher, "unknown input");
	}

	private static Object parsed(CommandDispatcher<Object> dispatcher, String tail) {
		var result = dispatcher.parse(CommandHelp.ROOT + " " + tail, new Object());
		assertTrue(result.getExceptions().isEmpty(), tail);
		assertFalse(result.getReader().canRead(), tail);
		var command = result.getContext().getCommand();
		assertNotNull(command, tail);
		return command;
	}
}
