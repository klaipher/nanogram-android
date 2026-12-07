package org.telegram.messenger.voip;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertSame;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

/** Opus DRED's gating (Telegram-Android 13.4.4's) with the weights built into libopus. */
public class OpusDredTest {

    @Test
    public void killedGroupCallsGetNothing() {
        assertSame(OpusDred.GroupSettings.NONE, OpusDred.groupSettings(true, 25, false, false));
        assertSame(OpusDred.GroupSettings.NONE, OpusDred.groupSettings(true, 100, false, true));
        assertEquals(0, OpusDred.GroupSettings.NONE.fixedPacketLossPercent);
        assertFalse(OpusDred.GroupSettings.NONE.receiveEnabled);
    }

    @Test
    public void groupSendersTakeTheServerLoss() {
        assertEquals(25, OpusDred.groupSettings(false, 25, false, false).fixedPacketLossPercent);
        assertEquals(60, OpusDred.groupSettings(false, 60, false, false).fixedPacketLossPercent);
        // group_call_dred_loss false or 0: no DRED sent, listening still on
        final OpusDred.GroupSettings noSend = OpusDred.groupSettings(false, 0, false, false);
        assertEquals(0, noSend.fixedPacketLossPercent);
        assertTrue(noSend.receiveEnabled);
    }

    @Test
    public void lowEndDevicesSendButDoNotRebuild() {
        final OpusDred.GroupSettings settings = OpusDred.groupSettings(false, 25, false, true);
        assertEquals(25, settings.fixedPacketLossPercent);
        assertFalse(settings.receiveEnabled);
    }

    @Test
    public void theReceiveKillSwitchStopsListeningOnly() {
        final OpusDred.GroupSettings settings = OpusDred.groupSettings(false, 25, true, false);
        assertEquals(25, settings.fixedPacketLossPercent);
        assertFalse(settings.receiveEnabled);
        assertTrue(OpusDred.groupSettings(false, 25, false, false).receiveEnabled);
    }

    @Test
    public void noWeightsArePassedOrAwaited() {
        assertNull(OpusDred.groupSettings(false, 25, false, false).weightsPath);
        assertNull(OpusDred.GroupSettings.NONE.weightsPath);
        assertNull(OpusDred.weightsForPrivateCall(0));
        final boolean[] ran = new boolean[1];
        OpusDred.whenReadyForGroupCall(0, () -> ran[0] = true);
        assertTrue(ran[0]);
    }
}
