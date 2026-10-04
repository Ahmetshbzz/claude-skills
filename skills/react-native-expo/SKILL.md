---
name: react-native-expo
description: Use when building an Expo or React Native app - Expo Router, New Architecture, EAS Build and Update, native modules, and performance tuning.
---

# React Native + Expo

With Expo SDK 55 and later, the New Architecture is always on and Expo Router is the standard for file-based routing.

## When to use
- Starting a new React Native project
- Migrating from React Navigation to Expo Router
- Setting up an EAS Build, Submit, and Update pipeline
- Adding performance tooling such as FlashList, Reanimated, or NativeWind
- Writing a native module through the Expo Modules API

## Core principles
- Prefer the managed workflow over bare React Native
- SecureStore for tokens and PII; AsyncStorage for session and preferences
- Server state in TanStack Query, client state in Zustand
- FlashList instead of FlatList for large lists
- Maestro instead of Detox for end-to-end tests

## References
- `references/overview.md` — project structure, EAS config, styling options, stack choices
- `references/patterns.md` — Expo Router, state management, native modules, performance, secure storage, deep links
- `references/examples.md` — code examples: tab layout, dynamic route, Zustand store, EAS config, Reanimated, Maestro
- `references/sources-and-confidence.md` — primary sources, version verification, confidence levels
