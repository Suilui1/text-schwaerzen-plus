plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// CI-Gerätetests (14.12.2026): Der GitHub-Emulator ist x86_64. Mit nur arm64 stürzte
// ML Kit dort ab (CI-Lauf 49350785457, StapelTest). -PciTestbau=true nimmt x86_64 für
// den Testbau hinzu; die ausgelieferte Fassung bleibt arm64 (16-KB-Warnung).
val ciTestbau = (project.findProperty("ciTestbau") as String?) == "true"

android {
    namespace = "de.juliusk.textschwaerzen"
    compileSdk = 34

    defaultConfig {
        applicationId = "de.juliusk.textschwaerzen"
        minSdk = 24
        targetSdk = 34
        // Eigene Zählung statt der Gradle-Voreinstellung „0.1.0": der Info-Knopf zeigte
        // sonst eine Fassung, die es seit Wochen nicht mehr gab (25.11.2026).
        versionCode = 138
        versionName = "2.10.104"
    }

    // Fester Signaturschlüssel im Projekt: sonst erzeugt jeder Bau-Rechner einen neuen
    // Debug-Schlüssel, und Android verweigert das Update über die alte Fassung
    // („lässt sich nicht über alte Version aktualisieren", 24.11.2026).
    // Signatur kommt aus der Umgebung (GitHub-Secret) — im Repository liegt kein
    // Schlüssel und kein Paßwort mehr (25.11.2026, Vorbereitung des öffentlichen Repos).
    val lagerPfad = System.getenv("SCHWAERZEN_KEYSTORE") ?: ""
    val lagerPass = System.getenv("SCHWAERZEN_STORE_PASS") ?: ""
    val lagerAlias = System.getenv("SCHWAERZEN_KEY_ALIAS") ?: "schwaerzen"
    val hatSignatur = lagerPfad.isNotEmpty() && File(lagerPfad).exists()

    signingConfigs {
        if (hatSignatur) {
            create("fest") {
                storeFile = file(lagerPfad)
                storePassword = lagerPass
                keyAlias = lagerAlias
                keyPassword = lagerPass
            }
        }
    }

    buildTypes {
        debug {
            // DEBUG IMMER SIGNIEREN (1.12.2026): Ohne Schlüssel entstand
            // »app-debug-unsigned.apk« — der Gerätetest konnte sie nicht installieren
            // (INSTALL_PARSE_FAILED_NO_CERTIFICATES). Gradle legt den Standardschlüssel
            // selbst an (~/.android/debug.keystore); für die Auslieferung gilt weiter
            // der eigene Schlüssel, wenn er hinterlegt ist.
            signingConfig = if (hatSignatur) signingConfigs.getByName("fest")
                            else signingConfigs.getByName("debug")
        }
        release {
            isMinifyEnabled = false
            signingConfig = if (hatSignatur) signingConfigs.getByName("fest") else null
        }
    }
    defaultConfig {
        // Gerätetests (UIAutomator) laufen über diesen Läufer — angestoßen mit
        // ./gradlew connectedDebugAndroidTest, gesteuert über Texte und Kennungen
        // statt über geratene Bildpunkte (1.12.2026).
        // Nur arm64 (14.12.2026): Die 32-Bit-Bibliotheken von ML Kit und Barcode sind
        // nicht 16-KB-tauglich; Android 16 zeigte deshalb beim Start die Warnung
        // »nicht mit 16 KB kompatibel«. arm64 deckt alle Geräte seit 2017.
        ndk {
            abiFilters += if (ciTestbau) listOf("arm64-v8a", "x86_64")
                           else listOf("arm64-v8a")
        }
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }
    testOptions {
        unitTests.isIncludeAndroidResources = true
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    // Gerätetests: UIAutomator steuert die Oberfläche wie ein Mensch, Espresso prüft
    // Zustände. Beides zusammen macht »jeder Knopf, jeder Dialog« meßbar.
    androidTestImplementation("androidx.test:core:1.6.1")
    androidTestImplementation("androidx.test:runner:1.6.2")
    androidTestImplementation("androidx.test:rules:1.6.1")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    androidTestImplementation("androidx.test.uiautomator:uiautomator:2.3.0")
    androidTestImplementation("androidx.test.espresso:espresso-core:3.6.1")
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.activity:activity-ktx:1.9.2")
    // Tesseract (tess-two) meldet auf dem Gerät "init fehlgeschlagen" — die Erkennung
    // startet dort nicht (Selbsttest vom 24.11.2026: 0 Wörter). ML Kit bringt sein Modell
    // im Paket mit, arbeitet offline und liefert Wortkästen.
    implementation("com.google.mlkit:text-recognition:16.0.1")
    // Weitere Schriftsysteme (Julius' Wahl „c", 24.11.2026): ML Kit kann nur diese fünf.
    implementation("com.google.mlkit:text-recognition-chinese:16.0.1")
    implementation("com.google.mlkit:text-recognition-japanese:16.0.1")
    implementation("com.google.mlkit:text-recognition-korean:16.0.1")
    implementation("com.google.mlkit:text-recognition-devanagari:16.0.1")
    // QR- und Strichcodes: sie enthalten dieselben Daten als Bild und blieben bei
    // "Alles" stehen (Julius' Fahrkarte, 24.11.2026).
    implementation("com.google.mlkit:barcode-scanning:17.3.0")
}

// Jeder Test meldet sich namentlich im Protokoll — sonst steht dort nur „BUILD SUCCESSFUL"
// und niemand sieht, ob die Prüfung überhaupt gelaufen ist (25.11.2026).
tasks.withType<Test>().configureEach {
    testLogging {
        events("passed", "failed", "skipped")
        showStandardStreams = false
    }
}
