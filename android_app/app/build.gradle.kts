plugins { id("com.android.application"); kotlin("android") }
android {
    namespace = "com.offlineshiksha"
    compileSdk = 34
    defaultConfig { applicationId = "com.offlineshiksha"; minSdk = 26; targetSdk = 34; versionCode = 1; versionName = "1.0" }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
    buildTypes { getByName("release") { isMinifyEnabled = false } }
}
dependencies { }
