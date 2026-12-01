package org.telegram.messenger.voip;

/**
 * Opus DRED in calls. Nanogram builds tgcalls without TGCALLS_ENABLE_OPUS_DRED and libopus without DRED
 * (shared/opus/opus-options.sh), as iOS and macOS do, so no call gets DRED weights: every call runs as without DRED
 * and nothing is downloaded. The API is Telegram-Android 13.4's, so the call code stays as upstream wrote it.
 */
public final class OpusDred {

    private OpusDred() {
    }

    public static final class GroupSettings {
        public final String weightsPath;
        public final int fixedPacketLossPercent;
        public final boolean receiveEnabled;

        GroupSettings(String weightsPath, int fixedPacketLossPercent, boolean receiveEnabled) {
            this.weightsPath = weightsPath;
            this.fixedPacketLossPercent = fixedPacketLossPercent;
            this.receiveEnabled = receiveEnabled;
        }

        public static final GroupSettings NONE = new GroupSettings(null, 0, false);
    }

    public static String weightsForPrivateCall(int account) {
        return null;
    }

    public static GroupSettings forGroupCall(int account) {
        return GroupSettings.NONE;
    }

    public static void whenReadyForGroupCall(int account, Runnable start) {
        start.run();
    }

    public static void prefetch(int account) {
    }
}
