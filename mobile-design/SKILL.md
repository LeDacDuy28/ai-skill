---
name: mobile-design
description: >-
  Mobile-first UX design, architecture, and ergonomics skill for iOS (SwiftUI, HIG) and Android (Jetpack Compose, Material Design 3) across React Native, Flutter, and native mobile apps. Enforces touch target ergonomics (44pt iOS / 48dp Android, Fitts' Law, thumb zone mapping), 60fps UI performance (FlatList/FlashList virtualization, New Architecture JSI/Fabric, avoid JS thread locks), offline-first sync, battery/OLED optimization, and platform-native gestures. Activate when designing mobile apps, building React Native or Flutter screens, optimizing mobile scroll performance, auditing touch ergonomics, or implementing iOS/Android navigation.
---

# Mobile Design System & Engineering for Antigravity IDE

A comprehensive mobile UX design, touch ergonomics, and engineering toolkit tailored for Google Antigravity IDE. Covers React Native (Expo), Flutter, iOS (SwiftUI), and Android (Jetpack Compose).

> **Core Philosophy:** Touch-first. Battery-conscious. Platform-respectful. Offline-capable.  
> **Golden Rule:** Mobile is NOT a small desktop. Design around human hand ergonomics, variable networks, and platform muscle memory.

---

## 1. Automated Mobile UX & Performance Auditor

Run the comprehensive mobile auditor (50+ checks covering touch targets, FlatList optimization, memory leaks, and secure storage):

```bash
# Audit a mobile codebase (React Native or Flutter)
python ~/.gemini/config/skills/mobile-design/scripts/mobile_audit.py ./mobile-app

# Output JSON report for automated CI/CD
python ~/.gemini/config/skills/mobile-design/scripts/mobile_audit.py ./mobile-app --json
```

---

## 2. In-Depth Reference Documentation

Consult these reference documents before writing mobile code:

- [Mobile Design Thinking](./mobile-design-thinking.md): Context-first reasoning framework preventing generic desktop assumptions.
- [Touch Psychology & Ergonomics](./touch-psychology.md): Fitts' Law for touch, Thumb Zone heatmaps, haptic feedback timing, and one-handed reachability.
- [Mobile Performance Optimization](./mobile-performance.md): 60fps scroll virtualization (`FlatList`/`FlashList`), React Native New Architecture (JSI/Fabric/TurboModules, Bridgeless default in RN 0.76+), and memory leak cleanup.
- [iOS Platform Conventions](./platform-ios.md): Apple Human Interface Guidelines (HIG), SF Symbols, Dynamic Type, and SwiftUI navigation patterns.
- [Android Platform Conventions](./platform-android.md): Material Design 3, Roboto type scale, Back gesture handling, and Jetpack Compose state boundaries.
- [Mobile Backend & Sync](./mobile-backend.md): Offline-first sync architectures, optimistic UI updates, and push notification payloads.
- [Mobile Navigation Systems](./mobile-navigation.md): Bottom tabs (max 5 items), deep linking URL schemas, and stack transition ergonomics.
- [Mobile Color & OLED](./mobile-color-system.md): OLED battery conservation, avoiding pure `#000000` smearing, and WCAG 2.2 contrast compliance.
- [Mobile Typography Reference](./mobile-typography.md): iOS Dynamic Type, Android `sp` type scale, contrast, and mobile readability.
- [Mobile Debugging Guide](./mobile-debugging.md): React Native DevTools, Reactotron, native logs (`logcat`/Xcode), and GPU profiling.
- [Mobile Testing Pyramid](./mobile-testing.md): Maestro, Detox, and platform-specific UI testing strategies.
- [Framework & State Decision Trees](./decision-trees.md): React Native vs Flutter vs Native selection matrices.

---

## 3. The Mobile Thumb Zone & Touch Ergonomics

```
┌─────────────────────────────┐
│      HARD TO REACH          │ ← Secondary info, back navigation, settings
│        (Stretch)            │
├─────────────────────────────┤
│      NATURAL REACH          │ ← Secondary CTAs, card scrolls, filters
│        (Comfort)            │
├─────────────────────────────┤
│      EASY TO REACH          │ ← PRIMARY CTAs, Bottom Tab Bar, Floating Action
│     (Natural Thumb Arc)     │ ← Core daily interaction zone
└─────────────────────────────┘
        [  HOME BAR  ]
```

> [!IMPORTANT]
> **Touch Target Rules:**
> - **iOS:** Minimum $44\text{pt} \times 44\text{pt}$ touch boundary.
> - **Android:** Minimum $48\text{dp} \times 48\text{dp}$ touch boundary.
> - **Spacing:** Always maintain at least $8\text{px}$–$12\text{px}$ gap between neighboring interactive touch targets to prevent accidental mis-taps.

---

## 4. Mobile Engineering Anti-Patterns (Never Do)

### ❌ Performance Anti-Patterns
- **Never use `<ScrollView>` for dynamic or unbounded lists:** Renders all items into memory at once, crashing low-end devices. Always use `<FlatList>`, `<FlashList>`, or `ListView.builder`.
- **Never pass inline arrow functions to `renderItem`:** Causes the entire list to re-render on every frame. Wrap item renderers in `React.memo` and use `useCallback`.
- **Never use array index as `keyExtractor`:** Causes visual glitches and corrupted component state upon item reordering or deletions.
- **Never animate layout properties (`width`, `height`, `top`, `margin`):** Forces CPU-bound layout recalculations. Animate only GPU-accelerated properties: `transform` and `opacity`.

### ❌ Security Anti-Patterns
- **Never store JWTs or tokens in unencrypted `AsyncStorage`:** Insecure on jailbroken/rooted devices. Use `Expo.SecureStore`, `Keychain` (iOS), or Android `DataStore` + `Google Tink` (backed by Android Keystore).
- **Never hardcode API secrets in client code:** Secrets can be extracted in seconds via APK/IPA reverse engineering. Use backend proxy endpoints or token exchange flows.

---

## 5. Platform Convergence vs Divergence

```
                      UNIFY (Same across both)       DIVERGE (Platform-specific feel)
                      ────────────────────────       ────────────────────────────────
Core Business Logic   ✅ Always                      -
Data & Sync Layer     ✅ Always                      -
API Endpoints         ✅ Always                      -

Navigation Gestures   -                              ✅ iOS: Left edge swipe | Android: System back
System Icons          -                              ✅ Apple SF Symbols     | Material Symbols 3
Pickers & Dialogs     -                              ✅ iOS Wheel / Sheet    | Android Dialog / Material Sheet
Action Confirmations  -                              ✅ iOS ActionSheet      | Android Bottom Sheet
```

---

## 6. Antigravity Mobile Review Workflow

When pair-programming or reviewing mobile screens in Antigravity:
1. **Confirm Platform & Framework:** Identify whether target is iOS, Android, or Cross-Platform (React Native / Flutter).
2. **Run Auditor:** Execute [`mobile_audit.py`](./scripts/mobile_audit.py) to catch touch target sizing, unmemoized list items, and missing key extractors.
3. **Verify Ergonomics:** Check that primary actions live in the thumb zone and touch targets meet $44\text{pt}$ / $48\text{dp}$ boundaries.
4. **Deliver Remediations:** Provide clickable links `[Screen.tsx:42](file:///path/to/Screen.tsx#L42)` and diff blocks with `React.memo` / `useCallback` patterns ready for `edit_file`.
