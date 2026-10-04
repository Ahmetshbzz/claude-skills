# Data & Storage (SDK 57)

SDK 57 did not change these APIs; the guidance below is carried over from SDK 56.

## Contents
- expo-file-system (object-oriented, default)
- File tasks, progress, cancellation
- File picking
- Legacy file-system API
- expo-sqlite
- expo-secure-store
- Class-based calendar / contacts / media-library

## expo-file-system (object-oriented, default)

The OO API is the default import; the function API moved to `/legacy`.
```ts
import { File, Directory, Paths } from 'expo-file-system';
```
`Paths` exposes base locations (e.g. `Paths.document`, `Paths.cache`). Construct and operate:
```ts
const file = new File(Paths.document, 'note.txt');
file.create();
file.write('hello');
const text = await file.text();  // Blob-like: text()/bytes()/base64()/arrayBuffer() (+ Sync variants)
const dir = new Directory(Paths.document, 'photos');
dir.create();
for (const entry of dir.list()) { /* ... */ }
```
**Breaking in SDK 56:** `copy()` and `move()` are async — `await file.copy(dest, { overwrite: true })`, or use `copySync()` / `moveSync()`. The `add` option is available on copy/move. `File.json()` and `File.formData()` exist as of 56.0.6.

## File tasks, progress, cancellation

Simple download with progress + cancel:
```ts
const controller = new AbortController();
const dest = new File(Paths.document, 'video.mp4');
const file = await File.downloadFileAsync(url, dest, {
  signal: controller.signal,
  onProgress: ({ bytesWritten, totalBytes }) => {/* update UI */},
  headers: { Authorization: `Bearer ${token}` },
});
// controller.abort() to cancel
```
Resumable / pausable transfers via task objects:
```ts
const task = File.createDownloadTask(url, dest, { onProgress });
await task.downloadAsync();      // task.pause(); task.resume(); task.cancel();
task.addListener('progress', (p) => {/* ... */});

const upload = file.createUploadTask(url, { uploadType, headers, fieldName, parameters, onProgress });
await upload.uploadAsync();      // upload.cancel(); (no pause for uploads)
```
Experimental `File.watch()` / `Directory.watch()` emit filesystem events; remove with the returned subscription.

## File picking

```ts
const picked = await File.pickFileAsync({
  multipleFiles: true,
  mimeTypes: ['image/*', 'application/pdf'],
});
if (!picked.canceled) {
  const files = picked.result;
}
```
Returns a pick result with `canceled`; on success, read `result` (`File` or `File[]` depending on `multipleFiles`).

## Legacy file-system API

For incremental migration only:
```ts
import * as FileSystem from 'expo-file-system/legacy';
// downloadAsync, uploadAsync, createDownloadResumable, getInfoAsync,
// readAsStringAsync, writeAsStringAsync, deleteAsync, copyAsync, moveAsync,
// makeDirectoryAsync, readDirectoryAsync
```
Note it as a deliberate stopgap when you use it.

## expo-sqlite

`import * as SQLite from 'expo-sqlite'`. SDK 56 uses native `ArrayBuffer` for blob columns (session changesets, bind params, blob returns). Sync signatures (`runSync`, `applyChangesetSync`, `invertChangesetSync`) accept `AnyArrayBuffer` (the old `JavaScriptArrayBuffer` is removed). Typical use:
```ts
const db = await SQLite.openDatabaseAsync('app.db');
await db.execAsync('CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT);');
await db.runAsync('INSERT INTO items (name) VALUES (?);', 'apple');
const rows = await db.getAllAsync('SELECT * FROM items;');
```

## expo-secure-store

`import * as SecureStore from 'expo-secure-store'`. Encrypted key-value storage for tokens/secrets; no notable API change in SDK 56 beyond the platform-min bump. `56.0.4` fixed an ESM import in the typed config plugin.
```ts
await SecureStore.setItemAsync('token', value);
const token = await SecureStore.getItemAsync('token');
```
Use this (not AsyncStorage) for credentials.

## Class-based calendar / contacts / media-library

All three are class-based and stable in SDK 56; legacy function APIs live under `…/legacy`.

**expo-media-library** — `Asset`, `Album`, `Query` (builder):
```ts
const assets = await new Query()
  .eq(AssetField.MEDIA_TYPE, MediaType.IMAGE)
  .lte(AssetField.HEIGHT, 1080)
  .orderBy(AssetField.CREATION_TIME)
  .limit(20)
  .exe();
const asset = await Asset.create(localUri, album);
```

**expo-contacts** — `Contact` (+ iOS `Container`, `Group`):
```ts
const contact = await Contact.create({
  givenName: 'John', familyName: 'Doe',
  phones: [{ label: 'mobile', number: '+12123456789' }],
});
const all = await Contact.getAll();
await contact.update(/* ... */);
await contact.delete();
```

**expo-calendar** — `ExpoCalendar`, `ExpoCalendarEvent`, `ExpoCalendarReminder`, `ExpoCalendarAttendee`:
```ts
const event = await calendar.createEvent({ title: 'Meeting' /* ... */ });
await event.update(/* ... */);
await event.delete();
```
Still-stable: `Calendar.getCalendars()`, `Calendar.listEvents()`, hooks `useCalendarPermissions()` / `useRemindersPermissions()`.

> Class names and `/legacy` paths are verified. Re-check individual method signatures against current docs before relying on exact names — some came from doc summaries.
