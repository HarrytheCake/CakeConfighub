package io.github.harrythecake.cakeconfighub.cloud;

import io.github.harrythecake.cakeconfighub.BuildFeatures;

import java.net.URI;
import java.util.List;
import java.util.Map;

/** The transport is available to local integration tests and development clients only. */
public interface CloudConnection {
	static CloudConnection open(String server, String token) throws CloudException {
		if (BuildFeatures.DEVELOPMENT) {
			return new HttpCloud(server, token);
		}
		throw new CloudException(CloudException.Reason.NO_SERVER, "Offline build");
	}

	record Hello(List<String> signin, Api.Limits limits) {
		public boolean mojang() {
			return signin.contains("mojang");
		}

		public boolean pairing() {
			return signin.contains("pairing");
		}

		/** Account keys and share links (PROTOCOL.md "Account keys"). */
		public boolean keys() {
			return signin.contains("key");
		}
	}

	record SignedIn(String token, String account, String label, String keptUntil) {
	}

	/**
	 * An account-key sign-in: {@code key} only when the server just made the account (normalized, checked), else null;
	 * {@code keySet} = when the account's key was last made (cleaned text), or null.
	 */
	record KeySignedIn(SignedIn signedIn, String key, String keySet) {
	}

	/** A new account key (normalized, checked) and when it was made. */
	record NewKey(String key, String keySet) {
	}

	/** One share link of the account: {@code code} normalized, {@code url} checked to be this server's link for it. */
	record Share(String id, int slot, String name, String code, String url, String created) {
	}

	record Challenge(String challenge, String serverId) {
	}

	/** One used slot. */
	record Slot(int slot, String name, long version, String changed, long size) {
	}

	record Slots(List<Slot> profiles, int max, String keptUntil) {
		public Slot byName(String name) {
			return profiles.stream().filter(s -> s.name().equals(name)).findFirst().orElse(null);
		}

		public Slot bySlot(int slot) {
			return profiles.stream().filter(s -> s.slot() == slot).findFirst().orElse(null);
		}
	}

	/** A downloaded profile: its JSON bytes, unpacked. */
	record Download(String name, long version, byte[] json) {
	}

	/**
	 * A put's or delete's answer: done ({@code version} = the new version), a conflict ({@code version} = the slot's
	 * current one, 0 = empty), or the name is in another slot ({@code takenBy}).
	 */
	record Write(boolean done, long version, int takenBy) {
		public boolean conflict() {
			return !done && takenBy == 0;
		}
	}

	URI base();

	String keptUntil();

	Hello hello() throws CloudException;

	Challenge challenge(String device) throws CloudException;

	SignedIn signinMojang(String challenge, String username, String device) throws CloudException;

	SignedIn pair(String code, String device) throws CloudException;

	KeySignedIn createAccount(String device) throws CloudException;

	KeySignedIn signinKey(String key, String device) throws CloudException;

	Download shared(String code, int maxUnpacked) throws CloudException;

	Map<String, Object> me() throws CloudException;

	void unpair() throws CloudException;

	String webLink() throws CloudException;

	NewKey newKey() throws CloudException;

	List<Share> shares() throws CloudException;

	Share share(int slot) throws CloudException;

	void revokeShare(String id) throws CloudException;

	void deleteAccount() throws CloudException;

	Slots profiles() throws CloudException;

	Download download(int slot, int maxUnpacked) throws CloudException;

	Write upload(int slot, long base, String name, byte[] gzip) throws CloudException;

	Write delete(int slot, long base) throws CloudException;
}
