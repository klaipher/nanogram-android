package org.telegram.messenger.voip;

import org.json.JSONException;
import org.json.JSONObject;
import org.telegram.messenger.FileLog;
import org.telegram.messenger.MessagesController;
import org.telegram.messenger.SharedConfig;

/**
 * Opus DRED (Deep REDundancy) in calls: every Opus packet carries up to 1 s of neural redundancy, from which a receiver
 * rebuilds lost speech (tgcalls group/GroupOpusDred.h). Telegram-Android 13.4.0's gating without its download: our
 * libopus has the weights compiled in (shared/opus/opus-options.sh), the same bytes Telegram's apps download
 * (messages.getVoipModels), so calls pass no weights, nothing is downloaded and a group call never waits for them.
 * <p>
 * Server keys (AppGlobalConfig): {@code group_call_dred_loss} (group senders, as on iOS),
 * {@code android_killswitch_disable_group_call_dred_receive} (group listeners) and
 * {@code android_killswitch_disable_call_dred}, which turns all of it off: group calls get {@link GroupSettings#NONE}
 * and a 1:1 call's custom parameters {@code "audio_dred": false} (upstream withholds the weights, which built-in weights
 * cannot). 1:1 calls are otherwise switched by tgcalls itself, from {@code audio_dred} in the call's custom parameters.
 * Devices of the low performance class do not rebuild from DRED in group calls (1:1 calls take one setting for sending
 * and receiving, so they keep both).
 */
public final class OpusDred {

    private static final String AUDIO_DRED = "audio_dred";

    private OpusDred() {
    }

    /** What a group call's main instance passes to tgcalls (a screen share passes nothing). */
    public static final class GroupSettings {
        // Always null: the weights are built into libopus
        public final String weightsPath;
        public final int fixedPacketLossPercent;
        public final boolean receiveEnabled;

        GroupSettings(String weightsPath, int fixedPacketLossPercent, boolean receiveEnabled) {
            this.weightsPath = weightsPath;
            this.fixedPacketLossPercent = fixedPacketLossPercent;
            this.receiveEnabled = receiveEnabled;
        }

        /** No DRED: a screen share, a live story, or DRED killed. */
        public static final GroupSettings NONE = new GroupSettings(null, 0, false);
    }

    // The server keys, each read in one place

    private static boolean isKilled(int account) {
        return MessagesController.getInstance(account).config.callDredKillswitch.get();
    }

    private static boolean isGroupReceiveKilled(int account) {
        return MessagesController.getInstance(account).config.groupCallDredReceiveKillswitch.get();
    }

    private static int groupLossPercent(int account) {
        return MessagesController.getInstance(account).config.groupCallDredLoss.get();
    }

    // Rebuilding from DRED costs about 6 ms of CPU per 10 ms of lost audio on a Cortex-A53, per speaker: low-end
    // devices listen without it (they still send it, a steady few percent of a core)
    private static boolean isLowEndDevice() {
        return SharedConfig.getDevicePerformanceClass() == SharedConfig.PERFORMANCE_CLASS_LOW;
    }

    /** The blob for a 1:1 call: none, the weights are built in (the kill switch acts on the custom parameters). */
    public static String weightsForPrivateCall(int account) {
        return null;
    }

    /** A 1:1 call's custom parameters for tgcalls: the server's, with {@code "audio_dred": false} while DRED is killed. */
    public static String customParametersForPrivateCall(int account, String serverParameters) {
        final boolean killed = isKilled(account);
        final String parameters = privateCallParameters(killed, serverParameters);
        if (killed && !parameters.equals(serverParameters) && parameters.equals(KILLED_ONLY)) {
            FileLog.d("OpusDred: DRED is killed; the call's custom parameters became " + KILLED_ONLY);
        }
        return parameters;
    }

    /** The DRED settings of a group call's main instance. */
    public static GroupSettings forGroupCall(int account) {
        return groupSettings(isKilled(account), groupLossPercent(account), isGroupReceiveKilled(account), isLowEndDevice());
    }

    /** Runs {@code start} at once: there is nothing to wait for. */
    public static void whenReadyForGroupCall(int account, Runnable start) {
        start.run();
    }

    /** Nothing to fetch. */
    public static void prefetch(int account) {
    }

    // The decisions, apart from the account and the device (OpusDredTest)

    static GroupSettings groupSettings(boolean killed, int lossPercent, boolean receiveKilled, boolean lowEndDevice) {
        if (killed) {
            return GroupSettings.NONE;
        }
        return new GroupSettings(null, lossPercent, !receiveKilled && !lowEndDevice);
    }

    // The server's parameters unless killed; killed, the same JSON object with "audio_dred": false, or only that when
    // they are empty or not a JSON object (tgcalls ignores a string that is not a JSON object, so nothing it would read
    // is lost, and its "audio_dred" default of true must not win).
    static final String KILLED_ONLY = "{\"" + AUDIO_DRED + "\":false}";

    static String privateCallParameters(boolean killed, String serverParameters) {
        if (!killed) {
            return serverParameters;
        }
        try {
            final boolean empty = serverParameters == null || serverParameters.trim().isEmpty();
            final JSONObject parameters = empty ? new JSONObject() : new JSONObject(serverParameters);
            parameters.put(AUDIO_DRED, false);
            return parameters.toString();
        } catch (JSONException e) {
            return KILLED_ONLY;
        }
    }
}
