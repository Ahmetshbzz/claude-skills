---
name: webview-and-hybrid-security
description: Use when testing an app's WebView or hybrid layer - JS bridges, deep links, file access, URL handling, or Cordova, Capacitor and React Native WebView.
---

# WebView and Hybrid Application Security

The embedded browser layer is the widest and least-audited attack surface in mobile apps: a web-origin bug can become a bridge running with native privileges.

## When to use
- The app contains a WebView or embedded browser
- A JavaScript bridge is defined (`addJavascriptInterface`, `WKScriptMessageHandler`)
- Deep links, App Links, or Universal Links are handled
- A hybrid framework is in use (Cordova, Capacitor, Ionic, RN WebView)
- The app loads `file://` or locally packaged content

## The core distinction
**The browser security model stays in the browser.** A bug that is low impact in a web page can become native privilege in a WebView, because bridges run with the app's own permissions. Impact comes not from the bug itself but from **what the bridge can do**. Start the analysis at the bridge, not at the page.

## Priority order
1. JavaScript bridge — which methods are exposed, what they do, which origins can reach them
2. URL load decisions — where `shouldOverrideUrlLoading` exists, and what happens when it does not
3. `file://` and local content access — is origin separation preserved
4. Deep link parameters — are they validated, and where do they flow
5. Web-origin content — does the app load remote content, or only its own server

## References
- `references/webview-attack-surface.md` — bridges, URL decisions, file access, TLS errors, and test methods
- `references/hybrid-and-deeplinks.md` — Cordova/Capacitor/RN structures, deep link and App/Universal Link security
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
