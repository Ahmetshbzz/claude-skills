# WebView Attack Surface

## 1. The JavaScript bridge — start the analysis here

The bridge grants native privilege to web content. Impact comes not from the size of the bug but from **what the bridge can do**.

| Platform | API | Default risk |
|---|---|---|
| Android | `addJavascriptInterface(obj, "name")` | API 17+ exposes only `@JavascriptInterface`-annotated methods; before that, all public methods are reflected (classic RCE) |
| iOS | `WKUserContentController.addScriptMessageHandler:name:` | No automatic reflection; only explicitly handled messages. Closed by default |
| Flutter | `webview_flutter` `JavascriptChannel` | An explicit method set per channel |
| React Native | `react-native-webview` `onMessage` plus `injectedJavaScript` | The same class of bug if the `onMessage` body is unvalidated |

**The critical question:** which origin can reach the bridge?

- If the WebView only loads content packaged inside the app, risk is low.
- If the WebView loads remote content (its own server, a shared domain, ads, an iframe, a URL arriving through a deep link), **an XSS in that content reaches the bridge.**
- If third-party scripts run on the same origin (analytics, ads, A/B tooling), those scripts reach the bridge too.

**Test — enumerate the bridge:**
```javascript
Java.perform(function () {
  var WV = Java.use('android.webkit.WebView');
  WV.addJavascriptInterface.overload('java.lang.Object', 'java.lang.String')
    .implementation = function (obj, name) {
      console.log('[bridge] ' + name + ' -> ' + obj.getClass().getName());
      var cls = obj.getClass();
      cls.getMethods().forEach(function (m) {
        console.log('   + ' + m.getName() + ' / ' + m.getReturnType().getName());
      });
      return this.addJavascriptInterface(obj, name);
    };
});
```

For every method, ask: are the parameters validated, does it reach a file, URL, or the network, and is its return value used as a trust boundary somewhere else.

## 2. URL load decisions

If `shouldOverrideUrlLoading` is absent (or returns `false`), the WebView handles all navigation internally. That means a link controlled by an attacker gets loaded into the WebView.

What to test:
- Can the `javascript:` scheme be loaded from inside the WebView (through unvalidated input to `loadUrl`).
- Is the `intent://` scheme handled, and if so, which component does it reach.
- Is navigation to an off-app domain blocked, or does it stay inside the WebView.
- Where does the input to `evaluateJavascript` calls come from.

A scheme check alone is not enough: a URL starting with `https://` can still point at an attacker's server. Host and path validation is required.

## 3. File access and origin separation

On Android, three settings are evaluated together: `setAllowFileAccess`, `setAllowFileAccessFromFileURLs`, `setAllowUniversalAccessFromFileURLs`.

With `allowUniversalAccessFromFileURLs` enabled, the `file://` origin can make requests to any origin — packaged local content stops being a trust boundary. The defaults change by API level; **check against the target's `minSdk`, do not assume.**

Test: load a local HTML page and try to reach another origin and `file://` paths from it using `fetch`/`XMLHttpRequest`.

## 4. TLS error handling

Calling `handler.proceed()` inside `onReceivedSslError` ignores certificate errors — an open door to MITM. The iOS counterpart is returning a `URLCredential` for any certificate in the `WKNavigationDelegate` challenge method.

Search for: `proceed()`, `SslErrorHandler`, `didReceive challenge`, `serverTrust`. This is a different finding from an SSL pinning bypass — here the app is leaving itself unprotected.

## 5. Debugging and side channels

- `WebView.setWebContentsDebuggingEnabled(true)` surviving into a release build means `chrome://inspect` can attach to the WebView and **call the bridge directly.** Searching the manifest for `debuggable` is not enough; this line is searched for separately.
- Without `WebViewAssetLoader`, local content loads over `file://`; using a virtual origin such as `https://appassets.androidplatform.net` preserves origin separation.
- If the object passed to `addJavascriptInterface` is a static singleton (shared across the app), a flaw in one WebView affects all of them.

## 6. Evidence standard

For a WebView finding: which origin ran the code, which bridge method was called, what it returned, and with which native privilege. "There is XSS" is not a finding — **which bridge it reaches** is the finding.

If there is no bridge and the content is not remote, the impact of an XSS stays inside that WebView; write it up without inflating it.
