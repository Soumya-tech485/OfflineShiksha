plugins {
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
