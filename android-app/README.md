# My Sugya for Android

The app is the website's reader with every page stored inside it, packaged with
[Capacitor](https://capacitorjs.com/). There is no second reader: a change to
`app.jsx` or to a page reaches the app at its next build.

| File | What it does |
| --- | --- |
| `build-www.mjs` | Runs the website's own build for the published tractates (`build:site`), then copies only what the reader asks for into `www/` |
| `test-www.mjs` | Every page is in the app, no working file is, and nothing loads from the internet |
| `native.js` | The bridge to the phone: sharing, the Back button, the color of the system bars. The website never loads it |
| `maven-mirror.gradle` | CI only: downloads build tools from Google's mirror of Maven Central |
| `android/` | The Android project. `ThemeBarsPlugin.java` is the only native code of our own |
| `android/app/src/androidTest/` | `ReaderTest`: the built app on a device with the network off |

## Build

Needs Node 24, JDK 21 and the Android SDK (`ANDROID_HOME`). Run `npm ci` in the
repository root and in this folder first.

```bash
npm run sync       # build the reader and copy it into the Android project
npm run test:www
npm run apk        # android/app/build/outputs/apk/debug/app-debug.apk
npm run bundle     # android/app/build/outputs/bundle/release/app-release.aab
```

`.github/workflows/android.yml` does this on every pull request that touches the
app or the reader's code, then runs `ReaderTest` on an emulator with no network.
It is not a required check. Page content alone does not start it.

## Facts that must not change by accident

- **App id `com.mysugya.app`.** Google Play treats another id as another app.
- **Version.** Taken from `VERSION`: 15.975 becomes version code 1500975. Google
  Play accepts only a higher number than the last upload.
- **The address the reader runs at (`https://localhost`).** Android files the
  reader's saved progress under it. Another scheme or host name loses it.
- **The upload key is not in this repository, which is public.** A release build
  is signed only when `MYSUGYA_KEYSTORE` (path) and `MYSUGYA_KEYSTORE_PASSWORD`
  are set. Google Play signs the app itself, so a lost upload key can be reset
  through Play support.
- **Free, no ads, nothing for sale.** The English is licensed CC BY-NC.

## Not in the app

The raw data view (`?view=data`) needs the complete data file, which the app
does not carry, so its hidden entry does nothing there. Text corrections reach
the phone with an app update; downloading changed pages is the next step.

`about.html` in the repository root holds the credits and the privacy policy for
both the website and the app. Google Play links to it. Update it in the same
pull request as any change to what is stored, sent or loaded.
