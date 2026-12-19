package com.me.musicmover;

import android.content.ComponentName;
import android.content.pm.PackageManager;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "IconCtl")
public class IconPlugin extends Plugin {
    private static final int COUNT = 6;

    @PluginMethod public void set(PluginCall c) {
        int idx = c.getInt("index", 0);
        if (idx < 0 || idx >= COUNT) { c.reject("Bad index"); return; }
        PackageManager pm = getContext().getPackageManager();
        String pkg = getContext().getPackageName();
        // сначала включаем новую, потом выключаем остальные: лаунчер не остаётся без иконки
        pm.setComponentEnabledSetting(new ComponentName(pkg, "com.me.musicmover.Icon" + idx),
            PackageManager.COMPONENT_ENABLED_STATE_ENABLED, PackageManager.DONT_KILL_APP);
        for (int i = 0; i < COUNT; i++) if (i != idx)
            pm.setComponentEnabledSetting(new ComponentName(pkg, "com.me.musicmover.Icon" + i),
                PackageManager.COMPONENT_ENABLED_STATE_DISABLED, PackageManager.DONT_KILL_APP);
        c.resolve();
    }
}
