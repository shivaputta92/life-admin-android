// Run after `npx cap add android`. Adds the Google sign-in return link and turns off Android backups
// (so your cached records never go into a cloud backup) and screenshots of the app.
import fs from 'node:fs';
const scheme = JSON.parse(fs.readFileSync('capacitor.config.json', 'utf8')).appId;
const mf = 'android/app/src/main/AndroidManifest.xml';
let x = fs.readFileSync(mf, 'utf8');
if (!x.includes(`android:scheme="${scheme}"`)) {
  const filter = `
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="${scheme}" />
            </intent-filter>`;
  x = x.replace(/(<activity[\s\S]*?<\/intent-filter>)/, `$1${filter}`);
}
x = x.replace(/android:allowBackup="true"/, 'android:allowBackup="false"');
fs.writeFileSync(mf, x);

// Block screenshots and the recent-apps preview of this app (it shows full document numbers).
const ma = 'android/app/src/main/java/' + scheme.replace(/\./g, '/') + '/MainActivity.java';
fs.writeFileSync(ma, `package ${scheme};

import android.os.Bundle;
import android.view.WindowManager;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_SECURE, WindowManager.LayoutParams.FLAG_SECURE);
    }
}
`);
console.log('Patched manifest and MainActivity for', scheme);
