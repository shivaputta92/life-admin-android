# Life Admin for Android

A **view-only** Android app for [Life Admin](https://github.com/shivaputta92/life-admin) (the Mac admin app).
It signs in with your own Google account, finds your "Life Admin" sheet in your own Google Drive, and lets you view records, search Drive and download files. It cannot upload, edit or delete anything.

- **Mac app** (other repo): the admin. Scans folders, uploads documents, Claude reads them, keeps your records in your Google Sheet.
- **This app**: the viewer, on your phone.

Giving it to other people (each uses their own data): see [SHARING.md](SHARING.md).

---

It signs in with Google's own page (OAuth + PKCE). The app holds no password and no client secret.

## 1. Create a Google sign-in (about 10 minutes, free)

1. Go to https://console.cloud.google.com and create a project (name it "Life Admin").
2. **APIs & Services > Library**: enable **Google Drive API** and **Google Sheets API**.
3. **APIs & Services > OAuth consent screen** (or "Google Auth Platform"): choose **External**, fill in the app name and your email, and add **yourself as a Test user**. Leave it in *Testing* mode.
   (Testing mode is fine for just you. To give the app to other people without adding each email, see [SHARING.md](SHARING.md): you publish the app instead.)
4. **Credentials > Create credentials > OAuth client ID > Android**:
   - Package name: `com.lifeadmin.personal`
   - SHA-1: from your debug keystore, run `keytool -list -v -keystore ~/.android/debug.keystore -alias androiddebugkey -storepass android -keypass android`
   - Open **Advanced settings** and turn on **Enable custom URI scheme**. This is required.
5. Copy the client ID (ends in `.apps.googleusercontent.com`).

## 2. Configure

```
cp www/config.example.js www/config.js     # then paste your client ID into config.js
```
`config.js` is git-ignored. Your Sheet ID can go there too, or be set later in the app's Settings tab.

## 3. Build the APK

Needs Node 18+, Java 17 and Android Studio (for the Android SDK). On the Mac:

```
npm install
npm run apk
```
The APK is at `android/app/build/outputs/apk/debug/app-debug.apk`.

## 4. Install on your phone

Copy the APK to the phone (AirDrop does not work for Android; use Google Drive, a USB cable with Android File Transfer, or `adb install app-debug.apk`).
Open it and allow "Install unknown apps" for the app you opened it from.

## Notes

- First launch: with the client ID in `config.js` there is nothing to paste (without it, the app shows a client ID box), then tap **Sign in with Google**, approve read-only access. The app then finds your "Life Admin" sheet in your own Google Drive by itself (or you can paste a link in **Settings**).
- **Download** saves a Drive file through Android's share sheet (Save to Files, open in another app). Google Docs, Sheets and Slides come as PDF.
- Records are cached on the phone so they open offline. **Sign out** clears them.
- Android backups and screenshots are turned off for this app (it shows full document numbers).
- Keep your phone's screen lock on. Anyone who can unlock the phone can open the app.
- Test the page without a phone: `python3 tests/mobile_test.py` (needs `pip install playwright`).
