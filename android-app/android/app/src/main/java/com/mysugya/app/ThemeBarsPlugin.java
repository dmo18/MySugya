package com.mysugya.app;

import android.content.res.Configuration;
import android.graphics.Color;
import android.view.View;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/** Paints the area behind the status and navigation bars in the reader's page color. */
@CapacitorPlugin(name = "ThemeBars")
public class ThemeBarsPlugin extends Plugin {

    private Integer shown;

    @PluginMethod
    public void setColor(PluginCall call) {
        final int color;
        try {
            color = Color.parseColor(call.getString("color", ""));
        } catch (IllegalArgumentException e) {
            call.reject("Not a color");
            return;
        }
        getActivity().runOnUiThread(() -> {
            shown = color;
            paint();
            call.resolve();
        });
    }

    private void paint() {
        if (shown != null) getActivity().getWindow().getDecorView().setBackgroundColor(shown);
    }

    /** Capacitor resets the color in a posted step when the phone's settings change, so paint after it. */
    @Override
    protected void handleOnConfigurationChanged(Configuration newConfig) {
        super.handleOnConfigurationChanged(newConfig);
        View decor = getActivity().getWindow().getDecorView();
        decor.post(() -> decor.post(this::paint));
    }
}
