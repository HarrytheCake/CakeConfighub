package io.github.harrythecake.cakeconfighub.configmap;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;

/** Which map counts when several places have one ({@link ConfigMaps#merge}, ADR 0021). */
class ConfigMapsTest {
	/** Maps written as "id=mod" or "id=mod,mod"; each one's title is where it comes from. */
	private static ConfigMaps.Loaded maps(String from, String... maps) {
		List<ConfigMaps.Source> sources = new ArrayList<>();
		for (String m : maps) {
			String[] p = m.split("=");
			sources.add(new ConfigMaps.Source(p[0], from + "/" + p[0], "{ mod: ['" + p[1].replace(",", "', '") + "'], title: '" + from
					+ "', file: 'config/" + p[0] + ".json', type: 'json', options: [ { key: 'on', type: 'bool' } ] }"));
		}
		ConfigMaps.Loaded out = ConfigMaps.load(sources);
		assertEquals(List.of(), out.problems());
		return out;
	}

	private static String merged(ConfigMaps.Loaded community, ConfigMaps.Part... parts) {
		List<String> out = new ArrayList<>();
		ConfigMaps.merge(List.of(parts), community).maps().forEach((id, m) -> out.add(id + ":" + m.title));
		return String.join(" ", out);
	}

	@Test
	void communityMapsFillTheGapsAndComeLast() {
		assertEquals("b:ours a:community", merged(maps("community", "a=a", "b=b"), new ConfigMaps.Part("cakeconfighub", maps("ours", "b=b"))));
	}

	@Test
	void aLaterPartReplacesAnEarlierMap() {
		assertEquals("b:ours a:pack", merged(maps("community"), new ConfigMaps.Part("cakeconfighub", maps("ours", "a=a", "b=b")),
				new ConfigMaps.Part("a", maps("mod", "a=a")), new ConfigMaps.Part(null, maps("pack", "a=a"))));
	}

	@Test
	void aModsOwnMapReplacesEveryCommunityMapOfThatMod() {
		assertEquals("a:mod b:community", merged(maps("community", "a=a", "a-legacy=a", "a-shared=other,a", "b=b"),
				new ConfigMaps.Part("a", maps("mod", "a=a"))));
	}

	@Test
	void aModsMapForAnotherModAndAPacksMapReplaceOnlyTheirId() {
		assertEquals("b:addon b-old:community", merged(maps("community", "b=b", "b-old=b"), new ConfigMaps.Part("addon", maps("addon", "b=b"))));
		assertEquals("b:pack b-old:community", merged(maps("community", "b=b", "b-old=b"), new ConfigMaps.Part(null, maps("pack", "b=b"))));
	}

	@Test
	void problemsOfEveryPlaceAreKept() {
		ConfigMaps.Loaded bad = ConfigMaps.load(List.of(new ConfigMaps.Source("x", "x", "{")));
		assertEquals(2, ConfigMaps.merge(List.of(new ConfigMaps.Part(null, bad)), bad).problems().size());
	}
}
