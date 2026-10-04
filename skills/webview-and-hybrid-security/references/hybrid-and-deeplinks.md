# Hybrid Structure and Deep Links

## 1. Hybrid frameworks

| Framework | Bridge mechanism | What to look for |
|---|---|---|
| **Cordova** | `addJavascriptInterface` (`_cordovaNative`) plus a `prompt()`-based `cordova.exec` | `allow-navigation` / `allow-intent` allowlists in `config.xml`; CSP; the plugin set (every plugin is new native surface) |
| **Capacitor** | A `postMessage` bridge, `Capacitor.Plugins` | `server.url` in `capacitor.config` — **a value pointing at a live-reload dev server in a release build means the app loads remote code**; `allowNavigation` |
| **React Native WebView** | `onMessage` plus `injectedJavaScript` | `originWhitelist`, `allowFileAccess`, `javaScriptEnabled`; what the injected script does |
| **Ionic** | Capacitor or Cordova underneath | Look at the underlying framework |
| **Flutter** | `webview_flutter` `JavascriptChannel` | Validation inside the channel methods; platform view differences |

The shared question: **which URLs does the app open inside the WebView, and which does it hand to the system browser?** A missing allowlist is the most common route for remote content to reach the bridge.

`server.url` in `capacitor.config` is a one-line, high-impact finding — check it first.

## 2. Deep links: verified or not

| Type | Android | iOS | Security |
|---|---|---|---|
| **Custom scheme** | `intent-filter` with `<data android:scheme="myapp">` | `CFBundleURLSchemes` | **Any app can register the same scheme and intercept it.** Unverified |
| **Verified link** | App Links: `android:autoVerify="true"` plus `/.well-known/assetlinks.json` | Universal Links: `apple-app-site-association` plus the `associated-domains` entitlement | Bound to the domain; only the verified app receives it |

The distinction matters:
- With a custom scheme, parameters can arrive from an attacker's app.
- Even with a verified link, parameters are **attacker-supplied** input (a link is sent to a user). Verification answers "which app opens this", not "is the content safe".

## 3. Validation and testing

A scheme check is **not** input validation. What to test:

1. **Host and path validation** — if a parameter like `myapp://open?url=...` flows into `loadUrl`, the scheme check protects nothing.
2. **Parameter injection** — do deep link parameters reach a WebView load, a file path, a SQL query, or an `Intent` extra.
3. **Path traversal** — does input like `myapp://file?path=../` escape the package.
4. **Intent redirection** — if an exported component takes a nested `Intent` from `getParcelableExtra` and starts it without validation, an attacker's app can run its own component with the app's privileges. Read every `exported="true"` component with this in mind.

**Test commands:**
```bash
# Android
adb shell am start -a android.intent.action.VIEW -d "myapp://open?url=https://attacker.example/"
adb shell am start -n <pkg>/<activity> --es <extra> <value>

# iOS (simulator or device)
xcrun simctl openurl booted "myapp://open?url=https://attacker.example/"
```

Build the inventory: every `intent-filter` and every `exported` component in `AndroidManifest.xml`; the scheme list and `associated-domains` in `Info.plist` on iOS. Each one is an entry point.

## 4. The iOS side — do not assume parity

WKWebView runs in a separate process and its bridge model differs from Android's (no automatic reflection, a message handler instead). A bridge flaw found on Android is **not valid on iOS** unless the mechanism exists there — verify it separately.

The risk sources shift on iOS: missing validation inside a `WKScriptMessageHandler`, scripts injected through `WKUserContentController`, `decisionHandler(.allow)` letting every request through, and a Universal Link handler that does not validate its parameters.

## 5. Reporting

Every deep link finding must state: which component, which parameter, which code path, which outcome. "There is a deep link" is not a finding; "this parameter flows there and does that" is.

If verified links are in use, write that up as **good practice** — it is a genuine improvement over a custom scheme.
