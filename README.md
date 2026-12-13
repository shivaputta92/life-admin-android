# Life Admin for Android

**A view-only Android app that finds your personal paperwork records in your own Google account, then lets you search and download your documents from your phone.** Passports, licenses, insurance, bills, paychecks and vault documents, with expiry countdowns, in one place.

It is the mobile half of a two-app system. The [Life Admin Mac app](https://github.com/shivaputta92/life-admin) is the admin: it scans folders, uploads documents, uses Claude to read them and keeps the records in a Google Sheet. This app is the viewer: it signs in with Google, finds that sheet in your Drive, and shows it. **There is no backend and no database.** Your data only ever moves between your phone and your own Google account.

<p align="center"><img src="docs/overview.png" alt="Sign in, Home, IDs, Bills, Pay, Vault and Search screens" width="100%"></p>
<p align="center"><sub>All screenshots use invented sample data.</sub></p>

## What it does

- **Finds your sheet by itself.** After sign-in it looks in your own Drive for a Google Sheet you own named "Life Admin…", so there is nothing to paste or configure. If there are several it asks you to pick one.
- **Home dashboard.** What expires in the next 90 days, bills due in 30 days, latest paycheck, with colour-coded countdowns and overdue flags.
- **Tabs for each kind of record.** IDs and policies, Bills, Pay (year totals, net pay hidden behind an eye toggle) and a Vault for documents that never expire.
- **Search.** One box searches your records and your whole Google Drive (full-text).
- **Download.** Any Drive file saves to the phone through Android's share sheet. Google Docs, Sheets and Slides are exported as PDF.
- **Works offline.** Records are cached on the device, and cleared on sign-out.

## Screens

| | | |
| --- | --- | --- |
| ![Home](docs/home.png) **Home** | ![IDs](docs/ids.png) **IDs & policies** | ![Bills](docs/bills.png) **Bills** |
| ![Pay](docs/pay.png) **Pay** | ![Vault](docs/vault.png) **Vault** | ![Search](docs/search.png) **Search + download** |

## Engineering notes

| Topic | What I did |
| --- | --- |
| **No backend** | A single static page (`www/index.html`, no framework, no build step) wrapped as an Android app with [Capacitor](https://capacitorjs.com). It calls the Google Drive and Sheets REST APIs directly. |
| **Auth** | Google OAuth 2.0 with **PKCE** through the system browser and a custom-scheme redirect. No client secret and no password in the app. A random `state` is checked on return, so a forged redirect is rejected (covered by a test). Tokens refresh silently. |
| **Least privilege** | Only the read-only Drive and Sheets scopes. The app cannot write, and a test asserts it never sends a non-GET request to Google. |
| **Safe rendering** | All text from Google is added to the page as text nodes, never as HTML. Drive search queries are escaped, including quotes and backslashes. |
| **Sensitive data handling** | Android backups and screenshots are turned off for the app, and the local cache is cleared on sign-out. Downloaded files go to the app cache and are deleted after the share sheet closes. |
| **Testing** | A headless-browser suite (Playwright, 28 checks) runs the real page against a mocked Google and mocked Capacitor plugins: sign-in and PKCE, sheet discovery (none, one, many), read-only behaviour, search, download and export, and error cases. |
| **Tooling** | `scripts/patch-android.mjs` adds the sign-in return link to the Android manifest after `cap add android`. A GitHub Actions workflow can build the APK. |

**Stack:** JavaScript (vanilla), HTML/CSS, Capacitor 6 (Android), Google Drive v3 and Sheets v4 REST APIs, OAuth 2.0 + PKCE, Playwright + Python for tests, GitHub Actions.

## Status

The web layer is covered by the automated tests above. The Android packaging (Capacitor, the share-sheet download, and Google sign-in through the system browser) has not yet been verified on a physical device, so expect small fixes on a first install.

Giving it to other people (each uses their own data): [SHARING.md](SHARING.md).

## Getting started

### 1. Create a Google sign-in (about 10 minutes, free)

1. Go to https://console.cloud.google.com and create a project (name it "Life Admin").
2. **APIs & Services > Library**: enable **Google Drive API** and **Google Sheets API**.
3. **APIs & Services > OAuth consent screen** (or "Google Auth Platform"): choose **External**, fill in the app name and your email, and add **yourself as a Test user**. Leave it in *Testing* mode.
   (Testing mode is fine for just you. To give the app to other people without adding each email, see [SHARING.md](SHARING.md): you publish the app instead.)
4. **Credentials > Create credentials > OAuth client ID > Android**:
   - Package name: `com.lifeadmin.personal`
   - SHA-1: from your debug keystore, run `keytool -list -v -keystore ~/.android/debug.keystore -alias androiddebugkey -storepass android -keypass android`
   - Open **Advanced settings** and turn on **Enable custom URI scheme**. This is required.
5. Copy the client ID (ends in `.apps.googleusercontent.com`).

### 2. Configure

```
cp www/config.example.js www/config.js     # then paste your client ID into config.js
```
`config.js` is git-ignored. Your Sheet ID can go there too, or be set later in the app's Settings tab.

### 3. Build the APK

Needs Node 18+, Java 17 and Android Studio (for the Android SDK). On the Mac:

```
npm install
npm run apk
```
The APK is at `android/app/build/outputs/apk/debug/app-debug.apk`.

### 4. Install on your phone

Copy the APK to the phone (AirDrop does not work for Android; use Google Drive, a USB cable with Android File Transfer, or `adb install app-debug.apk`).
Open it and allow "Install unknown apps" for the app you opened it from.

### Notes

- First launch: with the client ID in `config.js` there is nothing to paste (without it, the app shows a client ID box), then tap **Sign in with Google**, approve read-only access. The app then finds your "Life Admin" sheet in your own Google Drive by itself (or you can paste a link in **Settings**).
- **Download** saves a Drive file through Android's share sheet (Save to Files, open in another app). Google Docs, Sheets and Slides come as PDF.
- Records are cached on the phone so they open offline. **Sign out** clears them.
- Android backups and screenshots are turned off for this app (it shows full document numbers).
- Keep your phone's screen lock on. Anyone who can unlock the phone can open the app.
- Test the page without a phone: `python3 tests/mobile_test.py` (needs `pip install playwright`).
