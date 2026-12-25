// What the reader needs from the phone. Loaded before the reader, only in the
// app: the website never sees this file.
import { App } from '@capacitor/app';
import { Capacitor, SystemBars, SystemBarsStyle, registerPlugin } from '@capacitor/core';
import { Share } from '@capacitor/share';

const SITE = 'https://dmo18.github.io/MySugya/';
const ThemeBars = registerPlugin('ThemeBars');

// The reader builds a link from its own address, which in the app is one that
// only exists on this phone. People get the website's address instead.
export function publicUrl(url) {
  const u = new URL(url, window.location.href);
  return u.origin === window.location.origin ? SITE + u.search + u.hash : u.href;
}

Object.defineProperty(navigator, 'share', {
  configurable: true,
  value: ({ title, text, url }) => Share.share({ title, text, url: url && publicUrl(url), dialogTitle: 'Share this sugya' }),
});

// Back goes one step back in the reader, and leaves the app from its first page.
App.addListener('backButton', ({ canGoBack }) => {
  if (canGoBack) window.history.back();
  else App.minimizeApp();
});

// The bars at the top and bottom of the screen follow the reader's own theme.
let shown = null;
function paintBars() {
  const color = getComputedStyle(document.documentElement).getPropertyValue('--bg').trim();
  const dark = document.documentElement.getAttribute('data-mode') === 'dark';
  if (!/^#[0-9a-f]{6}$/i.test(color) || shown === color + dark) return;
  shown = color + dark;
  if (Capacitor.isNativePlatform()) {
    // The style first: setting it also resets the color behind the bars.
    SystemBars.setStyle({ style: dark ? SystemBarsStyle.Dark : SystemBarsStyle.Light });
    ThemeBars.setColor({ color });
  }
}
new MutationObserver(paintBars).observe(document.documentElement, { attributes: true });
window.addEventListener('load', paintBars);

// The raw data view reads the complete data file, which the app does not carry.
document.addEventListener('click', (e) => {
  if (e.target.closest && e.target.closest('.lf-version')) { e.preventDefault(); e.stopPropagation(); }
}, true);

window.MySugyaNative = { publicUrl };
