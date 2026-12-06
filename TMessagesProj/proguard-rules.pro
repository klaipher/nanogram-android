-keep public class com.google.android.gms.* { public *; }
-keepnames @com.google.android.gms.common.annotation.KeepName class *
-keepclassmembernames class * {
    @com.google.android.gms.common.annotation.KeepName *;
}

-keep @interface androidx.annotation.Keep
-keep @androidx.annotation.Keep class * { *; }
-keepclasseswithmembers class * { @androidx.annotation.Keep *; }

# R8 removes the constructor call of an unused library object but keeps its new-instance.
# ART registers the finalizer at allocation, so such a Path is finalized with mNativePath == 0,
# and on Android 6-7.1 the native Path finalizer dereferences it (SIGSEGV in FinalizerDaemon).
# Calls to kept constructors are never dropped, and kept Path fields keep their constructed values.
-keepclassmembers class * extends android.graphics.Path {
    <init>(...);
}
-keepclassmembers,allowobfuscation class * {
    android.graphics.Path *;
    android.graphics.Path[] *;
}

-keep class org.webrtc.* { *; }
-keep class org.webrtc.audio.* { *; }
# jni_zero (WebRTC M159): native code binds Java_org_jni_1zero_GEN_1JNI_* symbols and looks up the runtime classes by name.
-keep class org.jni_zero.** { *; }
# org.telegram.messenger: only the names that native code and reflection resolve at runtime.
# Before changing these rules run NanogramR8KeepRulesTest (checks the theme-description-fields block).
# Static JNI exports Java_org_telegram_messenger_<Class>_<method> (Utilities, Intro, MediaController, MrzRecognizer).
-keepclasseswithmembers,includedescriptorclasses class org.telegram.messenger.* {
    native <methods>;
}
# gifvideo.cpp: FindClass + GetMethodID, called from the native reader.
-keep class org.telegram.messenger.AnimatedFileDrawableStream {
    int read(int, int);
    void cancel();
    boolean isFinishedLoadingFile();
    boolean isCanceled();
    java.lang.String getFinishedFilePath();
}
# NotificationBadge.BADGERS holds class literals, instances are made with Class.newInstance().
-keep class org.telegram.messenger.NotificationBadge$* implements org.telegram.messenger.NotificationBadge$Badger {
    <init>();
}
-keep class org.telegram.messenger.camera.* { *; }
-keep class org.telegram.messenger.secretmedia.* { *; }
-keep class org.telegram.messenger.support.* { *; }
-keep class org.telegram.messenger.support.* { *; }
-keep class org.telegram.messenger.time.* { *; }
-keep class org.telegram.messenger.video.* { *; }
-keep class org.telegram.messenger.voip.* { *; }
-keep class org.telegram.SQLite.** { *; }
-keep class org.telegram.tgnet.ConnectionsManager { *; }
-keep class org.telegram.tgnet.NativeByteBuffer { *; }
-keep class org.telegram.tgnet.RequestTimeDelegate { *; }
-keep class org.telegram.tgnet.RequestDelegate { *; }
-keep class org.telegram.ui.Stories.recorder.FfmpegAudioWaveformLoader { *; }
# NanogramOpusDecoder: ffmpeg_jni.cc registers its natives with RegisterNatives by name (voice-message enhancement).
-keepclasseswithmembers,includedescriptorclasses class org.telegram.messenger.nanogram.NanogramOpusDecoder {
    native <methods>;
}
# ThemeDescription finds the fields it recolours by name with getDeclaredField
-keepclassmembernames,allowoptimization class org.telegram.ui.** {
    <fields>;
}
# ThemeDescription.applyReflectedFieldColor reads and writes those fields by name (getDeclaredField), and a
# field only used by reflection is removed or inlined by R8 even when its name is kept. One exact rule per
# (class, field) pair that a `new ThemeDescription(..., new Class[]{X.class}, new String[]{"field"}, ...)` names.
# NanogramR8KeepRulesTest fails when a new pair is added without a rule here. The failure message lists the missing Class.field pairs; add one -keepclassmembers rule per pair.
# BEGIN theme-description-fields
-keepclassmembers class org.telegram.ui.Cells.ArchivedStickerSetCell {
    *** addButton;
}
-keepclassmembers class org.telegram.ui.Components.ChatActivityEnterView {
    *** cancelBotButton;
    *** messageEditText;
    *** paint;
    *** sendButton;
}
-keepclassmembers class org.telegram.ui.Cells.ChatUnreadCell {
    *** backgroundLayout;
}
-keepclassmembers class org.telegram.ui.Cells.ContextLinkCell {
    *** backgroundPaint;
}
-keepclassmembers class org.telegram.ui.Cells.CreationTextCell {
    *** imageView;
}
-keepclassmembers class org.telegram.ui.Cells.DialogRadioCell {
    *** textView;
}
-keepclassmembers class org.telegram.ui.Cells.FeaturedStickerSetCell {
    *** addButton;
}
-keepclassmembers class org.telegram.ui.FiltersSetupActivity$FilterCell {
    *** optionsImageView;
}
-keepclassmembers class org.telegram.ui.Components.FilterTabsView {
    *** selectorDrawable;
}
-keepclassmembers class org.telegram.ui.Components.FragmentContextView {
    *** frameLayout;
    *** titleTextView;
}
-keepclassmembers class org.telegram.ui.Cells.GroupCreateUserCell {
    *** checkBox;
}
-keepclassmembers class org.telegram.ui.Cells.HeaderCell {
    *** textView2;
}
-keepclassmembers class org.telegram.ui.Cells.InviteUserCell {
    *** checkBox;
    *** statusTextView;
}
-keepclassmembers class org.telegram.ui.Cells.LoadingCell {
    *** progressBar;
}
-keepclassmembers class org.telegram.ui.Cells.LocationDirectionCell {
    *** frameLayout;
}
-keepclassmembers class org.telegram.ui.Cells.ManageChatUserCell {
    *** statusColor;
    *** statusOnlineColor;
}
-keepclassmembers class org.telegram.ui.Cells.NotificationsCheckCell {
    *** checkBox;
}
-keepclassmembers class org.telegram.ui.Cells.PollEditTextCell {
    *** checkBox;
    *** deleteImageView;
    *** moveImageView;
    *** textView2;
}
-keepclassmembers class org.telegram.ui.Components.ScrollSlidingTextTabStrip {
    *** selectorDrawable;
}
-keepclassmembers class org.telegram.ui.Cells.SendLocationCell {
    *** imageView;
}
-keepclassmembers class org.telegram.ui.Cells.SessionCell {
    *** onlineTextView;
}
-keepclassmembers class org.telegram.ui.Cells.SettingsSuggestionCell {
    *** detailTextView;
    *** noButton;
    *** yesButton;
}
-keepclassmembers class org.telegram.ui.Cells.SharedAudioCell {
    *** checkBox;
}
-keepclassmembers class org.telegram.ui.Cells.SharedDocumentCell {
    *** checkBox;
    *** dateTextView;
    *** extTextView;
    *** nameTextView;
    *** thumbImageView;
}
-keepclassmembers class org.telegram.ui.Cells.SharedLinkCell {
    *** checkBox;
}
-keepclassmembers class org.telegram.ui.Cells.StickerSetCell {
    *** checkBox;
}
-keepclassmembers class org.telegram.ui.Cells.StickerSetNameCell {
    *** buttonView;
    *** textView;
    *** urlTextView;
}
-keepclassmembers class org.telegram.ui.Components.StorageUsageView {
    *** paintFill;
}
-keepclassmembers class org.telegram.ui.Cells.TextCell {
    *** imageView;
    *** textView;
}
-keepclassmembers class org.telegram.ui.Cells.TextCheckCell {
    *** checkBox;
    *** textView;
}
-keepclassmembers class org.telegram.ui.Cells.TextCheckCell2 {
    *** checkBox;
}
-keepclassmembers class org.telegram.ui.ProxyListActivity$TextDetailProxyCell {
    *** valueTextView;
}
-keepclassmembers class org.telegram.ui.Cells.TextSettingsCell {
    *** textView;
}
-keepclassmembers class org.telegram.ui.Components.UndoView {
    *** undoImageView;
}
-keepclassmembers class org.telegram.ui.Cells.UserCell {
    *** nameTextView;
    *** statusOnlineColor;
}
-keepclassmembers class org.telegram.ui.Cells.UserCell2 {
    *** statusColor;
    *** statusOnlineColor;
}# END theme-description-fields
-keep class androidx.mediarouter.app.MediaRouteButton { *; }
-keepclassmembers class ** {
    @android.webkit.JavascriptInterface <methods>;
}

-keep class org.telegram.utils.code.highlight.PrismaHighlighter {
    private static native <methods>;
}

# https://developers.google.com/ml-kit/known-issues#android_issues
-keep class com.google.mlkit.nl.languageid.internal.LanguageIdentificationJni { *; }
# Same for translation (com.google.mlkit:translate): libtranslate_jni.so exports static
# Java_com_google_mlkit_nl_translate_internal_TranslateJni_native{Init,Destroy,Translate} and calls back the
# static newLoadingException/newTranslateException by name. The AAR's own rules only keep native method names
# and @UsedByNative members, nothing keeps the class itself or the callbacks if R8 optimizes them.
-keep class com.google.mlkit.nl.translate.internal.TranslateJni { *; }

# WidgetSandbox: JNI_OnLoad uses RegisterNatives; backend methods are called by native workers.
-keep class org.telegram.utils.twidget.WidgetSandboxNative { *; }
# The client's share (filters, gesture arbiter) in the client library: static Java_* exports, resolved by name.
-keepclasseswithmembers,includedescriptorclasses class org.telegram.utils.twidget.WidgetClientNative {
    native <methods>;
}
-keep class org.telegram.utils.twidget.WidgetSandboxBackend { *; }
# The isolated engine process's backend (WidgetEngineService): the same JNI callbacks.
-keep class org.telegram.utils.twidget.WidgetEngineBackend { *; }
# The app zygote instantiates it by the name in the manifest (android:zygotePreloadName).
-keep class org.telegram.utils.twidget.WidgetEnginePreload { *; }

# Huawei Services
-keep class com.huawei.hianalytics.**{ *; }
-keep class com.huawei.updatesdk.**{ *; }
-keep class com.huawei.hms.**{ *; }

# Don't warn about checkerframework and Kotlin annotations
-dontwarn org.checkerframework.**
-dontwarn javax.annotation.**

-keep class io.nano.tex.** {*;}

# Narrower alternative, not applied by default (ANDROID-R8-1): proguard-rules-tgnet-narrow.pro
-keep class org.telegram.tgnet.** { *; }

# JLatexMath: macro/atom classes are loaded reflectively by Class.forName
-keep class org.scilab.forge.jlatexmath.** { *; }
-keep class ru.noties.jlatexmath.** { *; }
-dontwarn org.scilab.forge.jlatexmath.**

# Use -keep to explicitly keep any other classes shrinking would remove
#-dontoptimize
#-dontobfuscate
