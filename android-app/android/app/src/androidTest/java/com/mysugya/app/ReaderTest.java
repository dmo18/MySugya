package com.mysugya.app;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import android.graphics.Bitmap;
import android.os.SystemClock;
import androidx.lifecycle.Lifecycle;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.File;
import java.io.FileOutputStream;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.After;
import org.junit.Before;
import org.junit.Test;
import org.junit.runner.RunWith;

/** The built app on a device. CI turns the network off before it runs. */
@RunWith(AndroidJUnit4.class)
public class ReaderTest {

    private static final String HOME = "https://localhost/";

    private ActivityScenario<MainActivity> app;

    @Before
    public void open() {
        app = ActivityScenario.launch(MainActivity.class);
        waitFor("document.querySelector('.landing') !== null");
    }

    @After
    public void close() {
        app.close();
    }

    private String js(String expression) {
        AtomicReference<String> result = new AtomicReference<>();
        CountDownLatch done = new CountDownLatch(1);
        app.onActivity((a) ->
            a.getBridge().getWebView().evaluateJavascript("String(" + expression + ")", (r) -> {
                result.set(r == null ? "" : r.replaceAll("^\"|\"$", ""));
                done.countDown();
            })
        );
        try {
            assertTrue("no answer to: " + expression, done.await(30, TimeUnit.SECONDS));
        } catch (InterruptedException e) {
            throw new AssertionError(e);
        }
        return result.get();
    }

    private void waitFor(String condition) {
        waitFor(condition, 90);
    }

    private void waitFor(String condition, int seconds) {
        long end = SystemClock.elapsedRealtime() + seconds * 1000L;
        while (SystemClock.elapsedRealtime() < end) {
            if ("true".equals(js(condition))) return;
            SystemClock.sleep(250);
        }
        throw new AssertionError("never true: " + condition + " at " + js("location.href") + ", files read: " + js("window.__read") + "\n" + js("document.body.innerText.slice(0, 300)"));
    }

    private void go(String address) {
        app.onActivity((a) -> a.getBridge().getWebView().loadUrl(HOME + address));
    }

    private void waitForDaf(String module, String daf) {
        waitFor("location.search === '?module=" + module + "&daf=" + daf + "' && document.querySelectorAll('.sugya[id]').length > 0");
    }

    private Bitmap picture(String name) throws Exception {
        SystemClock.sleep(1500);
        Bitmap shot = InstrumentationRegistry.getInstrumentation().getUiAutomation().takeScreenshot();
        File dir = InstrumentationRegistry.getInstrumentation().getTargetContext().getExternalFilesDir(null);
        try (FileOutputStream out = new FileOutputStream(new File(dir, name + ".png"))) {
            shot.compress(Bitmap.CompressFormat.PNG, 100, out);
        }
        return shot;
    }

    @Test
    public void readsWithoutANetwork() throws Exception {
        // navigator.onLine is always true in an app without the network-state permission.
        js("(window.__net = '', fetch('https://dmo18.github.io/MySugya/favicon.svg', { mode: 'no-cors', cache: 'no-store' }).then(() => { window.__net = 'on'; }, () => { window.__net = 'off'; }), 0)");
        waitFor("window.__net !== ''");
        assertEquals("the network must be off for this test", "off", js("window.__net"));
        picture("home");
        go("?module=yoma&daf=2a");
        waitForDaf("yoma", "2a");
        Bitmap page = picture("yoma-2a").copy(Bitmap.Config.ARGB_8888, false);
        String color = js("getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()");
        assertEquals("the status bar has the page's color", color, String.format("#%06x", page.getPixel(4, 4) & 0xffffff));
        go("?module=kiddushin&daf=40b");
        waitForDaf("kiddushin", "40b");
        picture("kiddushin-40b");
        go("about.html");
        waitFor("document.querySelector('#privacy') !== null");
        picture("about");
    }

    @Test
    public void everyPageIsInTheApp() {
        app.onActivity((a) ->
            a
                .getBridge()
                .getWebView()
                .evaluateJavascript(
                    "window.__pages = 'working'; window.__read = 0;" +
                    "(async () => { let n = 0; const files = [], bad = [];" +
                    "for (const m of MYSUGYA_MANIFEST) { if (!m.split) continue;" +
                    "const index = await (await fetch('modules/' + m.id + '/index.json')).json();" +
                    "for (const d of Object.keys(index.dapim)) { n++;" +
                    "for (const f of ['daf/', 'assets/talmuddev/', 'assets/tosafot/']) files.push('modules/' + m.id + '/' + f + d + '.json'); } }" +
                    "const reader = async () => { for (let f; (f = files.pop()); window.__read++) {" +
                    "try { JSON.parse(await (await fetch(f)).text()); } catch (e) { bad.push(f); } } };" +
                    "await Promise.all([1, 2, 3, 4, 5, 6].map(reader));" +
                    "window.__pages = n >= 335 && !bad.length ? 'all' : n + ' pages, unreadable: ' + bad.join(', '); })()",
                    null
                )
        );
        // About a thousand files, and the emulator in CI is slow.
        waitFor("window.__pages !== 'working'", 300);
        assertEquals("all", js("window.__pages"));
    }

    @Test
    public void backTurnsOnePageAndThenLeaves() {
        go("?module=yoma&daf=2b");
        waitForDaf("yoma", "2b");
        js("document.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true }))");
        waitForDaf("yoma", "3a");
        back();
        waitForDaf("yoma", "2b");
        back();
        waitFor("document.querySelector('.landing') !== null");
        back();
        long end = SystemClock.elapsedRealtime() + 15_000;
        while (app.getState() == Lifecycle.State.RESUMED && SystemClock.elapsedRealtime() < end) SystemClock.sleep(200);
        assertTrue("Back from the first page leaves the app", app.getState() != Lifecycle.State.RESUMED);
    }

    private void back() {
        app.onActivity((a) -> a.getOnBackPressedDispatcher().onBackPressed());
    }

    @Test
    public void aSharedLinkIsTheWebsites() {
        assertEquals(
            "https://dmo18.github.io/MySugya/?module=yoma&daf=2a#yoma-002a-s01",
            js("MySugyaNative.publicUrl(location.origin + '/?module=yoma&daf=2a#yoma-002a-s01')")
        );
    }
}
