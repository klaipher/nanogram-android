package org.telegram.messenger.voip;

import android.Manifest;
import android.annotation.TargetApi;
import android.content.pm.PackageManager;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioPlaybackCaptureConfiguration;
import android.media.AudioRecord;
import android.media.projection.MediaProjection;
import android.os.Build;

import org.telegram.messenger.ApplicationLoader;
import org.telegram.messenger.FileLog;
import org.telegram.messenger.nanogram.NanogramLog;

/**
 * Nanogram: the device audio of a group screen share (the sound apps play), captured with AudioPlaybackCapture on the
 * share's MediaProjection and handed to the presentation instance (addExternalAudioSamples: 48 kHz mono s16). Upstream
 * 13.4.4 dropped this with the legacy audio device module. Android 10+ and the microphone permission only; stop() has to
 * return before the instance is stopped.
 */
@TargetApi(29)
public final class ScreenAudioCapture {

    private static final int SAMPLE_RATE = 48000;
    private static final int BLOCK_BYTES = SAMPLE_RATE / 100 * 2;
    private static final long PROJECTION_WAIT_MS = 5000;

    private final Object lock = new Object();
    private final NativeInstance target;
    private Thread thread;
    private boolean stopped;
    private AudioRecord record;

    private ScreenAudioCapture(NativeInstance target) {
        this.target = target;
    }

    public static ScreenAudioCapture start(NativeInstance target) {
        if (target == null || Build.VERSION.SDK_INT < 29 || ApplicationLoader.applicationContext == null
            || ApplicationLoader.applicationContext.checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            return null;
        }
        final ScreenAudioCapture capture = new ScreenAudioCapture(target);
        capture.thread = new Thread(capture::run, "tg_screen_audio");
        capture.thread.start();
        return capture;
    }

    public void stop() {
        final Thread t;
        final AudioRecord r;
        synchronized (lock) {
            stopped = true;
            t = thread;
            r = record;
            record = null;
        }
        if (r != null) {
            try {
                r.stop();
            } catch (Throwable ignore) {
                NanogramLog.ignored("screen audio: stop the record", ignore);
            }
            r.release();
        }
        if (t != null && t != Thread.currentThread()) {
            t.interrupt();
            try {
                t.join(1000);
            } catch (InterruptedException ignore) {
                Thread.currentThread().interrupt();
            }
        }
    }

    private void run() {
        MediaProjection projection = null;
        final long until = System.currentTimeMillis() + PROJECTION_WAIT_MS;
        try {
            while (projection == null && System.currentTimeMillis() < until) {
                synchronized (lock) {
                    if (stopped) return;
                }
                projection = VideoCapturerDevice.getMediaProjection();
                if (projection == null) Thread.sleep(100);
            }
            if (projection == null) return;
            final AudioPlaybackCaptureConfiguration config = new AudioPlaybackCaptureConfiguration.Builder(projection)
                .addMatchingUsage(AudioAttributes.USAGE_MEDIA)
                .addMatchingUsage(AudioAttributes.USAGE_GAME)
                .build();
            final AudioFormat format = new AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_16BIT).setSampleRate(SAMPLE_RATE).setChannelMask(AudioFormat.CHANNEL_IN_MONO).build();
            final int min = AudioRecord.getMinBufferSize(SAMPLE_RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
            final AudioRecord created = new AudioRecord.Builder().setAudioPlaybackCaptureConfig(config).setAudioFormat(format).setBufferSizeInBytes(Math.max(min, BLOCK_BYTES * 8)).build();
            if (created.getState() != AudioRecord.STATE_INITIALIZED) {
                created.release();
                return;
            }
            synchronized (lock) {
                if (stopped) {
                    created.release();
                    return;
                }
                record = created;
            }
            created.startRecording();
            final byte[] block = new byte[BLOCK_BYTES];
            while (true) {
                final int read = created.read(block, 0, BLOCK_BYTES);
                if (read <= 0) {
                    if (read < 0) break;
                    continue;
                }
                synchronized (lock) {
                    if (stopped) break;
                    target.addExternalAudioSamples(block, read);
                }
            }
        } catch (InterruptedException ignore) {
            // ignored: stop() interrupts this thread to end it.
        } catch (Throwable e) {
            FileLog.e(e);
        }
    }
}
