import os, subprocess, base64, secrets as pysec
R = os.path.dirname(os.path.abspath(__file__))
KS = os.path.join(R, "release.keystore"); CREDS = os.path.join(R, "release_credentials.txt")
B64 = os.path.join(R, "release_keystore.b64.txt"); KP = os.path.join(R, "student-app", "keystore.properties")
if not os.path.isfile(KS):
    pw = pysec.token_urlsafe(18)
    subprocess.run(["keytool","-genkeypair","-v","-keystore",KS,"-alias","offlineshiksha",
        "-keyalg","RSA","-keysize","2048","-validity","10000",
        "-storepass",pw,"-keypass",pw,
        "-dname","CN=OfflineShiksha, OU=Education, O=OfflineShiksha, C=IN"], check=True)
    open(CREDS, "w").write("alias=offlineshiksha\npassword=%s\n" % pw)
    open(KP, "w").write("storeFile=../release.keystore\nstorePassword=%s\nkeyAlias=offlineshiksha\nkeyPassword=%s\n" % (pw, pw))
    open(B64, "w").write(base64.b64encode(open(KS, "rb").read()).decode())
    print("keystore generated; credentials in release_credentials.txt; base64 in release_keystore.b64.txt")
else:
    print("keystore already exists, reusing")

gi = os.path.join(R, ".gitignore"); g = open(gi).read()
for pat in ["release.keystore", "release_credentials.txt", "release_keystore.b64.txt", "keystore.properties"]:
    if pat not in g: g += "\n" + pat
open(gi, "w").write(g)

open(os.path.join(R, "student-app", "app", "build.gradle.kts"), "w").write('''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}
android {
    namespace = "com.offlineshiksha"
    compileSdk = 34
    defaultConfig {
        applicationId = "com.offlineshiksha"
        minSdk = 26
        targetSdk = 34
        versionCode = 2
        versionName = "1.1"
    }
    signingConfigs {
        create("release") {
            val kp = File(rootProject.projectDir, "keystore.properties")
            if (kp.exists()) {
                val props = java.util.Properties()
                props.load(kp.inputStream())
                storeFile = File(props.getProperty("storeFile"))
                storePassword = props.getProperty("storePassword")
                keyAlias = props.getProperty("keyAlias")
                keyPassword = props.getProperty("keyPassword")
            }
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = false
            val kp = File(rootProject.projectDir, "keystore.properties")
            if (kp.exists()) signingConfig = signingConfigs.getByName("release")
        }
        debug { }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
dependencies { }
''')

open(os.path.join(R, ".github", "workflows", "build-apk.yml"), "w").write('''name: Build APK
on:
  push:
    branches: [ main, master ]
    tags: [ 'v*' ]
  workflow_dispatch:
permissions:
  contents: write
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'
      - name: Accept SDK licenses
        run: |
          yes | "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --licenses >/dev/null 2>&1 || true
      - name: Install SDK packages
        run: |
          "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" \\
            "platform-tools" "platforms;android-34" "build-tools;34.0.0"
      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.7'
      - name: Decode release keystore (only if secrets exist)
        if: ${{ secrets.KEYSTORE_BASE64 != '' }}
        run: |
          echo "${{ secrets.KEYSTORE_BASE64 }}" | base64 -d > release.keystore
          printf 'storeFile=../release.keystore\\nstorePassword=${{ secrets.KEY_PASSWORD }}\\nkeyAlias=offlineshiksha\\nkeyPassword=${{ secrets.KEY_PASSWORD }}\\n' > student-app/keystore.properties
      - name: Point AGP at the SDK
        run: echo "sdk.dir=$ANDROID_HOME" > student-app/local.properties
      - name: Assemble signed release APK
        if: ${{ secrets.KEYSTORE_BASE64 != '' }}
        run: cd student-app && gradle assembleRelease --no-daemon --stacktrace
      - name: Assemble debug APK (fallback when no secrets)
        if: ${{ secrets.KEYSTORE_BASE64 == '' }}
        run: cd student-app && gradle assembleDebug --no-daemon --stacktrace
      - name: Stage APK
        run: |
          if [ -f student-app/app/build/outputs/apk/release/app-release.apk ]; then
            cp student-app/app/build/outputs/apk/release/app-release.apk OfflineShiksha.apk
            echo "SIGNED RELEASE BUILD"
          else
            cp student-app/app/build/outputs/apk/debug/app-debug.apk OfflineShiksha.apk
            echo "DEBUG FALLBACK BUILD"
          fi
          ls -lh OfflineShiksha.apk
      - uses: actions/upload-artifact@v4
        with:
          name: OfflineShiksha-apk
          path: OfflineShiksha.apk
          retention-days: 90
      - name: Publish Release on tag
        if: startsWith(github.ref, 'refs/tags/v')
        uses: softprops/action-gh-release@v2
        with:
          files: OfflineShiksha.apk
          name: OfflineShiksha APK
          body: Android APK. Release-signed when repo secrets are configured.
''')

open(os.path.join(R, "scripts", "build_release.sh"), "w").write('''#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
[ -f release_credentials.txt ] || { echo "Run step29_sign.py first."; exit 1; }
PW=$(grep '^password=' release_credentials.txt | cut -d= -f2)
printf 'storeFile=../release.keystore\\nstorePassword=%s\\nkeyAlias=offlineshiksha\\nkeyPassword=%s\\n' "$PW" "$PW" > student-app/keystore.properties
GRADLE="$ROOT/.tools/gradle/gradle-8.7/bin/gradle"
[ -x "$GRADLE" ] || { echo "Local Gradle missing (your network blocked it). Use CI instead: push a v* tag."; exit 1; }
cd student-app && "$GRADLE" assembleRelease --no-daemon
cp app/build/outputs/apk/release/app-release.apk "$ROOT/dist/OfflineShiksha-signed.apk"
echo "SIGNED APK: $ROOT/dist/OfflineShiksha-signed.apk"
''')
os.chmod(os.path.join(R, "scripts", "build_release.sh"), 0o755)
print("STEP29 COMPLETE")
