# Life Admin for everyone: two apps, each person's own data

Every person uses both apps with **their own Google account**. Nobody shares a Sheet or a Drive folder, and the person who gives out the app never sees anyone's data.

| | What it is | Who runs it |
| --- | --- | --- |
| **Mac app** | The admin app. Scans folders, uploads documents, Claude reads them, files them in your Drive, keeps your records in your Google Sheet. Uses **your own Claude account** and its Google Drive, Sheets and Gmail connections. | Each person, on their Mac. |
| **Android app (APK)** | A view-only app. Finds **your** Life Admin sheet in **your** Google Drive, then lets you view records, search Drive and download files. It cannot upload, edit or delete. | Each person, on their phone. |

All uploads happen on the Mac. The phone shows what the Mac saved.

---

## Part A: The person giving out the app (owner), one time

1. **Switch the Google sign-in to "In production"** so you do not have to add anyone's email: Google Cloud Console > your project > **Google Auth Platform > Audience > Publish app**. After that, any Google account can sign in. Each person still sees Google's "hasn't verified this app" warning and taps through it.
2. **Build the APK once with your client ID inside it** ([README](README.md), steps 1 to 3: put the client ID in `config.js` before `npm run apk`). People then never see or paste a client ID.
3. Send everyone the **same APK** and Part B.

Limits to know about, from Google's documentation:
- An app that has not been through Google's verification is capped at **100 new users in total**, and every user sees the unverified-app screen. Going past that means Google's verification review, which for `drive.readonly` is a long process.
- Google can change these rules. If sign-in ever stops working for new people, check the OAuth consent screen page in your Cloud project first.
- If you would rather stay in *Testing* mode, you must add each person's Gmail under **Audience > Test users** (also up to 100), and Google may ask them to sign in again every 7 days.

The client ID is not a password and gives you no access to anyone's data. Each person's phone talks to Google directly.

---

## Part B: Message to send each person (copy and paste)

> **Life Admin setup**
>
> **On your Mac (admin app, about 10 minutes)**
> You need the Claude desktop app, a paid Claude account, and your Google Drive and Google Sheets connected in Claude (Settings > Connectors).
> Open a new chat in Claude and paste this:
>
> ```
> Set up the Life Admin Mac app for me from https://github.com/shivaputta92/life-admin
> 1. Read the README. Publish index.html as a private artifact called "Life Admin" with these capabilities: desktop; sample with images; mcp with Google Sheets (get_values, update_values) and Google Drive (search_files, create_file).
> 2. In my Google Drive create a Google Sheet named "Life Admin Records" with a tab "Records" and this header in A1:M1: id, kind, title, category, date, amount, recur, gross, net, file, notes, paid, lastPaid
> 3. Connect the app to that Sheet (Connections tab), then show me how to install it as a Mac app.
> ```
> Then install it as a Mac app and use **Add** to drop in documents or scan your folders.
>
> **On your Android phone (view and download, about 1 minute)**
> 1. Open the APK I sent you. If Android asks, allow **Install unknown apps**, then tap **Install**.
> 2. Open **Life Admin** and tap **Sign in with Google**. Choose the same Google account you use on the Mac. Google will say *"Google hasn't verified this app"*. This is normal. Tap **Advanced**, then **Go to … (unsafe)**, then **Continue**.
> 3. The app finds your "Life Admin Records" sheet in your own Drive. Your records show on Home, IDs, Bills, Pay and Vault. **Search** looks through your Drive, and **Download** saves a file to your phone.
>
> The phone app is view-only. Keep your screen lock on, because it shows full document numbers.

*Note for the owner: the Mac steps use the Mac repo's README setup, driven by Claude. They have not been run on a fresh account yet, so try them once on your own account before sending this out.*

---

## What the Android app can and cannot do

| | |
| --- | --- |
| Reads | Your own records sheet, and your own Drive for search. |
| Downloads | Any file in your Drive. Google Docs, Sheets and Slides are saved as PDF. Files over 40 MB open in Drive instead. |
| Changes | Nothing. It has no write permission. |
| Finds the sheet by | A Google Sheet you own whose name contains "Life Admin". If you have several, it asks you to pick one. If there is none, it tells you to set up the Mac app first. |
| Stored on the phone | A cached copy of the records so they open offline. **Sign out** clears it. Android backups and screenshots are off for the app. |
| Remove access | In the app: Settings > **Sign out**. Or https://myaccount.google.com/permissions |
