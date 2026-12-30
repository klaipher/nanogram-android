package org.telegram.messenger;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;

import java.util.concurrent.ConcurrentHashMap;
import org.telegram.messenger.nanogram.NanogramLog;

/** Device-dependent or behaviour-changing experiments. A flag with a solid device signal is automatic until a tester sets it either way; the rest are off until switched on in Debug settings. */
public final class NanogramExperiments {

    public static final String ADAPTIVE_REFRESH_RATE = "adaptiveRefreshRate";
    public static final String SELF_MANAGED_TELECOM = "selfManagedTelecom";
    public static final String PROGRESS_NOTIFICATIONS = "progressNotifications";
    public static final String SYSTEM_PHOTO_PICKER = "systemPhotoPicker";

    private static final String PREFS = "nanogram_experiments";
    private static final ConcurrentHashMap<String, Boolean> cache = new ConcurrentHashMap<>();

    private NanogramExperiments() {
    }

    public static boolean isEnabled(String key) {
        Boolean cached = cache.get(key);
        if (cached != null) {
            return cached;
        }
        boolean value = false;
        try {
            Context context = ApplicationLoader.applicationContext;
            if (context != null) {
                SharedPreferences prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
                value = resolve(prefs.contains(key) ? prefs.getBoolean(key, false) : null, autoDefault(key));
                cache.put(key, value);
            }
        } catch (Throwable e) {
            FileLog.e(e);
        }
        return value;
    }

    public static boolean resolve(Boolean stored, boolean auto) {
        return stored != null ? stored : auto;
    }

    public static boolean autoDefault(String key) {
        return ADAPTIVE_REFRESH_RATE.equals(key) && NanogramMediaCapabilities.autoAdaptiveRefresh(Build.VERSION.SDK_INT, NanogramDisplay.defaultDisplayHasArr());
    }

    public static boolean isOverridden(String key) {
        try {
            return ApplicationLoader.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE).contains(key);
        } catch (Throwable e) {
            NanogramLog.ignored("experiments: look up a stored choice", e);
            return false;
        }
    }

    public static void clearOverride(String key) {
        cache.remove(key);
        try {
            ApplicationLoader.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().remove(key).apply();
        } catch (Throwable e) {
            FileLog.e(e);
        }
    }

    public static void setEnabled(String key, boolean enabled) {
        cache.put(key, enabled);
        try {
            SharedPreferences prefs = ApplicationLoader.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            prefs.edit().putBoolean(key, enabled).apply();
        } catch (Throwable e) {
            FileLog.e(e);
        }
    }
}
