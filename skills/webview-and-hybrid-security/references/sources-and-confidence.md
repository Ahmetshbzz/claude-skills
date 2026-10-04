# Sources and confidence

Last primary-source review: 2026-09-19. WebView setting defaults change by API level; verify against the target's `minSdk`, do not assume from this file.

## Primary sources

- [Android WebView reference](https://developer.android.com/reference/android/webkit/WebView) — `addJavascriptInterface`, `setAllowFileAccess*`, `setWebContentsDebuggingEnabled` and their defaults.
- [Android WebView guide](https://developer.android.com/develop/ui/views/layout/webapps/webview) — secure configuration and `WebViewAssetLoader`.
- [Android App Links](https://developer.android.com/training/app-links) — `autoVerify` and `assetlinks.json` verification.
- [Apple WKWebView](https://developer.apple.com/documentation/webkit/wkwebview) — `WKScriptMessageHandler` and the navigation delegate model.
- [Apple — Allowing apps and websites to link to your content](https://developer.apple.com/documentation/xcode/allowing-apps-and-websites-to-link-to-your-content) — Universal Links and `apple-app-site-association`.
- [Cordova security guide](https://cordova.apache.org/docs/en/latest/guide/appdev/security/) — allowlists, CSP, plugin surface.
- [Capacitor documentation](https://capacitorjs.com/docs) — `server.url`, `allowNavigation`, the bridge model.
- [OWASP MASTG](https://mas.owasp.org/MASTG/) — platform interaction test methods.
- [Frida JavaScript API](https://frida.re/docs/javascript-api/) — bridge enumeration and runtime observation.

## Confidence

- **High** — the bridge call was observed at runtime; the calling origin and the return value are recorded; the finding was verified by reverting it.
- **Medium** — found by reading code, not triggered at runtime; or a setting's default was not verified against the target's `minSdk`.
- **Low** — impact inferred from the presence of an API (writing RCE because `addJavascriptInterface` was seen); or the finding carried over from another platform.

## Reverification triggers

Application version, target `minSdk`, platform version, hybrid framework version, and WebView engine updates. The Chrome/WebView engine updates separately — engine behaviour can change while the application version stays fixed.
