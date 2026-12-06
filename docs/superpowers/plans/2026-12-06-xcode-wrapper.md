# Xcode WKWebView Wrapper Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a minimal SwiftUI/Xcode project that wraps memory.html in a WKWebView, ready for App Store submission.

**Architecture:** A new Xcode project `MemoApp` lives at `/Users/Matilda_1/memo-projekt48/MemoApp/`. A `WebView.swift` wraps WKWebView in a UIViewRepresentable, loading `memory.html` from the app bundle. `build.py` is extended to copy the latest built web files into the Xcode bundle automatically. A WKUserScript removes the desktop phone-frame CSS at runtime so the app fills the screen natively.

**Tech Stack:** Swift 5.9, SwiftUI, WKWebView, iOS 16+, Xcode 15+

---

## File Map

| Action | Path | Responsibility |
|---|---|---|
| Create | `MemoApp/MemoApp/MemoApp.swift` | @main App entry point |
| Create | `MemoApp/MemoApp/ContentView.swift` | Root SwiftUI view |
| Create | `MemoApp/MemoApp/WebView.swift` | WKWebView UIViewRepresentable |
| Create | `MemoApp/MemoApp/web/` | Bundle directory holding memory.html + firebase.js |
| Modify | `memory-demo/build.py` | Copy built web files into MemoApp/MemoApp/web/ |

---

## Task 1: Create Xcode project (manual)

**Files:** Xcode GUI

- [ ] **Step 1: Create new project in Xcode**

  Open Xcode → File → New → Project → iOS → App.
  - Product Name: `MemoApp`
  - Team: your Apple developer team
  - Organization Identifier: `se.happytech` (or your bundle ID prefix)
  - Bundle Identifier will be: `se.happytech.MemoApp`
  - Interface: **SwiftUI**
  - Language: **Swift**
  - Uncheck "Include Tests"
  - Save to: `/Users/Matilda_1/memo-projekt48/MemoApp`

- [ ] **Step 2: Verify project structure**

  In Xcode's file navigator you should see:
  ```
  MemoApp/
    MemoApp.swift
    ContentView.swift
    Assets.xcassets
    Preview Content/
  ```

- [ ] **Step 3: Create web folder inside MemoApp group**

  In Xcode file navigator: right-click `MemoApp` group → "New Group" → name it `web`.
  This folder will hold the HTML/JS assets.

- [ ] **Step 4: Commit initial project**

  ```bash
  cd /Users/Matilda_1/memo-projekt48
  git add MemoApp/
  git commit -m "feat: add Xcode project skeleton"
  ```

---

## Task 2: Create WebView.swift

**Files:**
- Create: `MemoApp/MemoApp/WebView.swift`

- [ ] **Step 1: Create WebView.swift**

  In Xcode: right-click `MemoApp` group → New File → Swift File → name it `WebView`.
  Replace the entire file contents with:

  ```swift
  import SwiftUI
  import WebKit

  struct WebView: UIViewRepresentable {

      func makeUIView(context: Context) -> WKWebView {
          let config = WKWebViewConfiguration()

          // Remove desktop phone-frame CSS injected for browser preview
          let removeFrame = WKUserScript(
              source: """
                  document.documentElement.style.background = '';
                  var b = document.body.style;
                  b.setProperty('width',      '100%',  'important');
                  b.setProperty('height',     '100dvh','important');
                  b.setProperty('border-radius', '0',  'important');
                  b.setProperty('box-shadow', 'none',  'important');
                  b.setProperty('transform',  'none',  'important');
              """,
              injectionTime: .atDocumentEnd,
              forMainFrameOnly: true
          )
          config.userContentController.addUserScript(removeFrame)

          // Allow inline media and autoplay
          config.allowsInlineMediaPlayback = true
          config.mediaTypesRequiringUserActionForPlayback = []

          let webView = WKWebView(frame: .zero, configuration: config)
          webView.scrollView.bounces = false
          webView.scrollView.isScrollEnabled = false
          webView.isOpaque = false
          webView.backgroundColor = .clear
          webView.scrollView.backgroundColor = .clear

          // Load memory.html from the app bundle
          if let htmlURL = Bundle.main.url(forResource: "memory", withExtension: "html", subdirectory: "web") {
              let webDir = htmlURL.deletingLastPathComponent()
              webView.loadFileURL(htmlURL, allowingReadAccessTo: webDir)
          }

          return webView
      }

      func updateUIView(_ uiView: WKWebView, context: Context) {}
  }
  ```

- [ ] **Step 2: Commit**

  ```bash
  git add MemoApp/MemoApp/WebView.swift
  git commit -m "feat: WKWebView wrapper with phone-frame reset"
  ```

---

## Task 3: Update ContentView.swift and MemoApp.swift

**Files:**
- Modify: `MemoApp/MemoApp/ContentView.swift`
- Modify: `MemoApp/MemoApp/MemoApp.swift`

- [ ] **Step 1: Replace ContentView.swift**

  ```swift
  import SwiftUI

  struct ContentView: View {
      var body: some View {
          WebView()
              .ignoresSafeArea()
      }
  }
  ```

- [ ] **Step 2: Replace MemoApp.swift**

  ```swift
  import SwiftUI

  @main
  struct MemoApp: App {
      var body: some Scene {
          WindowGroup {
              ContentView()
                  .preferredColorScheme(.none)
          }
      }
  }
  ```

- [ ] **Step 3: Commit**

  ```bash
  git add MemoApp/MemoApp/ContentView.swift MemoApp/MemoApp/MemoApp.swift
  git commit -m "feat: ContentView uses full-screen WebView"
  ```

---

## Task 4: Copy web assets into Xcode bundle

**Files:**
- Modify: `memory-demo/build.py`

The Xcode `web/` folder needs `memory.html` and `firebase.js`. We extend `build.py` to copy them automatically every time you build.

- [ ] **Step 1: Add copy step to build.py**

  Add these lines at the end of `memory-demo/build.py` (after the `shutil.copy("firebase.js", "docs/firebase.js")` line):

  ```python
  # Copy web assets into Xcode bundle
  xcode_web = os.path.join(os.path.dirname(__file__), "../MemoApp/MemoApp/web")
  os.makedirs(xcode_web, exist_ok=True)
  shutil.copy("memory.html", os.path.join(xcode_web, "memory.html"))
  shutil.copy("firebase.js", os.path.join(xcode_web, "firebase.js"))
  ```

- [ ] **Step 2: Run build.py and verify files appear**

  ```bash
  cd /Users/Matilda_1/memo-projekt48/memory-demo
  python3 build.py && echo "OK"
  ls ../MemoApp/MemoApp/web/
  ```
  Expected output:
  ```
  OK
  firebase.js  memory.html
  ```

- [ ] **Step 3: Add web files to Xcode project**

  In Xcode file navigator: right-click the `web` group → "Add Files to MemoApp" → navigate to `MemoApp/MemoApp/web/` → select both files → make sure "Copy items if needed" is **unchecked** and "Add to target: MemoApp" is **checked** → Add.

  Verify: select `memory.html` in navigator → in the File Inspector (right panel) → "Target Membership" → MemoApp is checked.

- [ ] **Step 4: Commit**

  ```bash
  cd /Users/Matilda_1/memo-projekt48
  git add memory-demo/build.py MemoApp/MemoApp/web/
  git commit -m "feat: build.py copies web assets into Xcode bundle"
  ```

---

## Task 5: Configure Info.plist

**Files:**
- Modify: `MemoApp/MemoApp/Info.plist` (or project settings in Xcode 15)

- [ ] **Step 1: Set portrait-only orientation**

  In Xcode: select the `MemoApp` project → target `MemoApp` → General tab → Deployment Info → Device Orientation: check only **Portrait**, uncheck Landscape Left and Landscape Right.

- [ ] **Step 2: Allow network access to Firebase CDN**

  Xcode 15+ allows all HTTPS by default. Verify: open `MemoApp/MemoApp/Info.plist` (right-click → Open As → Source Code). It should NOT have `NSAllowsArbitraryLoads`. If it does, remove it. Firebase uses HTTPS so no special ATS key is needed.

- [ ] **Step 3: Set display name**

  In Info.plist (Source Code view), verify or add:
  ```xml
  <key>CFBundleDisplayName</key>
  <string>Memo</string>
  ```

- [ ] **Step 4: Commit**

  ```bash
  git add MemoApp/
  git commit -m "feat: portrait-only, display name Memo"
  ```

---

## Task 6: Test in Simulator

**Files:** none

- [ ] **Step 1: Select iPhone 15 simulator**

  In Xcode: top bar simulator picker → iPhone 15 (or iPhone 16).

- [ ] **Step 2: Build and run**

  Press `Cmd+R`. Expected: app launches, shows Memo home screen (blue background, hand-drawn look) filling the full screen, no phone frame border.

- [ ] **Step 3: Test solo game**

  Tap "Medium" → cards appear → tap two cards → they flip → match/miss logic works. This confirms the web app runs correctly in WKWebView.

- [ ] **Step 4: Test multiplayer lobby**

  Tap "Multiplayer" → 2 players → Medium → lobby opens with a room code and QR. This confirms Firebase SDK loads from CDN.

  Note: Firebase requires network access. Simulator has network by default.

- [ ] **Step 5: Commit if all passes**

  ```bash
  git commit --allow-empty -m "test: verified in iPhone 15 simulator"
  ```

---

## Task 7: App icon

**Files:**
- Modify: `MemoApp/MemoApp/Assets.xcassets/AppIcon.appiconset/`

- [ ] **Step 1: Generate app icon from existing PNG**

  `build.py` already generates `docs/icon-512.png` (a butter star on blue background). Run:

  ```bash
  cd /Users/Matilda_1/memo-projekt48/memory-demo
  python3 build.py
  ```

  The 512px icon is at `docs/icon-512.png`.

- [ ] **Step 2: Add icon in Xcode**

  In Xcode: click `Assets.xcassets` → `AppIcon`. Drag `memory-demo/docs/icon-512.png` onto the **1024×1024** slot ("App Store iOS" / "1x" in Xcode 15 single-size mode).

  Xcode 15 uses a single 1024×1024 icon. If you see multiple slots, use the 1024pt @1x slot.

- [ ] **Step 3: Verify icon appears**

  Run the app in simulator (`Cmd+R`). Press Home (or Cmd+Shift+H in simulator) → long-press the app icon on the home screen → verify it shows the star icon.

- [ ] **Step 4: Commit**

  ```bash
  git add MemoApp/MemoApp/Assets.xcassets/
  git commit -m "feat: app icon (butter star)"
  ```

---

## Task 8: Archive and validate for App Store

**Files:** none — done in Xcode GUI

- [ ] **Step 1: Set bundle identifier and version**

  Xcode → target MemoApp → General:
  - Bundle Identifier: `se.happytech.MemoApp` (must match App Store Connect)
  - Version: `1.0`
  - Build: `1`

- [ ] **Step 2: Select "Any iOS Device (arm64)" as destination**

  In the simulator picker, choose "Any iOS Device (arm64)" (not a simulator).

- [ ] **Step 3: Archive**

  Xcode menu → Product → Archive. Wait for the build to complete. The Organizer window opens automatically.

- [ ] **Step 4: Validate**

  In Organizer → click "Validate App" → follow the prompts (requires Apple Developer account signed in). Expected: "No issues were found."

- [ ] **Step 5: Distribute (when ready)**

  In Organizer → "Distribute App" → "App Store Connect" → follow prompts to upload.

  Note: You need an app record created in App Store Connect first (appstoreconnect.apple.com → My Apps → + New App).

- [ ] **Step 6: Final commit**

  ```bash
  git commit --allow-empty -m "Steg 3 complete: Xcode wrapper ready for App Store"
  ```
