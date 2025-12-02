plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    id("org.jetbrains.kotlin.plugin.compose")
    id("jacoco")
}

android {
    namespace = "com.campusyap"
    // Bump to API 36 to satisfy newer AndroidX artifacts that require compileSdk >= 36
    compileSdk = 36

    defaultConfig {
        applicationId = "com.campusyap"
        minSdk = 26
        // Keep targetSdk in sync with compileSdk
        targetSdk = 36
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        debug {
            enableUnitTestCoverage = true
            enableAndroidTestCoverage = true
        }
        release {
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    testOptions {
        unitTests {
            isIncludeAndroidResources = true
            isReturnDefaultValues = true
        }
    }

    buildFeatures {
        compose = true
    }

    composeOptions {
        kotlinCompilerExtensionVersion = "1.7.3"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    // Use explicit Compose BOM coordinate to avoid stale catalog/cache resolving older BOM versions
    implementation(platform("androidx.compose:compose-bom:2025.11.01"))
    testImplementation(platform("androidx.compose:compose-bom:2025.11.01"))
    androidTestImplementation(platform("androidx.compose:compose-bom:2025.11.01"))

    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.graphics)
    implementation(libs.androidx.compose.ui.tooling)
    implementation(libs.androidx.compose.ui.tooling.preview)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.material3.adaptive.navigation.suite)
    // Material icons
    implementation("androidx.compose.material:material-icons-extended")

    // Network
    implementation(libs.retrofit)
    implementation(libs.retrofit.converter.gson)
    implementation(libs.okhttp.logging)

    // Coroutines
    implementation(libs.kotlinx.coroutines.android)
    testImplementation(libs.kotlinx.coroutines.test)

    // DataStore
    implementation(libs.androidx.datastore.preferences)

    implementation(libs.androidx.lifecycle.runtime.ktx)
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.6.2")


    testImplementation(libs.junit)
    testImplementation(libs.mockito.core)
    testImplementation(libs.mockito.kotlin)
    // MockWebServer available for JVM tests as well (aids static analysis / IDE)
    testImplementation("com.squareup.okhttp3:mockwebserver:4.11.0")
    androidTestImplementation(libs.androidx.junit)
    androidTestImplementation(libs.androidx.espresso.core)
    androidTestImplementation("androidx.compose.ui:ui-test-junit4:1.9.5")
    // MockWebServer for instrumentation tests
    androidTestImplementation("com.squareup.okhttp3:mockwebserver:4.11.0")
    debugImplementation(libs.androidx.compose.ui.tooling)
    debugImplementation(libs.androidx.compose.ui.test.manifest)
}

// Custom task to generate unified test and coverage reports in docs/android
tasks.register("generateTestReports") {
    group = "reporting"
    description = "Generates HTML test reports and coverage reports in docs/android (unit tests only)"

    dependsOn("testDebugUnitTest", "createDebugUnitTestCoverageReport")

    doLast {
        val docsAndroidDir = File(project.rootDir, "docs/test_reports/android")
        if (!docsAndroidDir.exists()) {
            docsAndroidDir.mkdirs()
        }

        val buildDir = layout.buildDirectory.get().asFile

        // Copy test reports
        val testReportSource = File(buildDir, "reports/tests/testDebugUnitTest")
        val testReportDest = File(docsAndroidDir, "test-report")
        if (testReportSource.exists()) {
            copy {
                from(testReportSource)
                into(testReportDest)
            }
            println("✓ Test reports copied to: ${testReportDest.absolutePath}")
        }

        // Copy coverage reports
        val coverageReportSource = File(buildDir, "reports/coverage/test/debug")
        val coverageReportDest = File(docsAndroidDir, "coverage-report")
        if (coverageReportSource.exists()) {
            copy {
                from(coverageReportSource)
                into(coverageReportDest)
            }
            println("✓ Coverage reports copied to: ${coverageReportDest.absolutePath}")
        }

        // Copy XML reports for CI/CD
        val coverageXml = File(buildDir, "reports/coverage/test/debug/report.xml")
        if (coverageXml.exists()) {
            copy {
                from(coverageXml)
                into(docsAndroidDir)
                rename { "coverage.xml" }
            }
            println("✓ Coverage XML copied to: ${File(docsAndroidDir, "coverage.xml").absolutePath}")
        }

        println("\n========================================")
        println("Test Reports Generated Successfully!")
        println("========================================")
        println("View test report: file://${testReportDest.absolutePath}/index.html")
        println("View coverage report: file://${coverageReportDest.absolutePath}/index.html")
        println("========================================\n")
    }
}

// Task to generate instrumentation (connected) test reports and coverage and copy to docs/test_reports/android_instrumentation
tasks.register("generateInstrumentationReports") {
    group = "reporting"
    description = "Runs connected instrumentation tests, generates coverage, and copies outputs to docs/test_reports/android_instrumentation"

    // Running connectedAndroidTest requires a device/emulator; createDebugAndroidTestCoverageReport may be produced by the Android Gradle plugin
    dependsOn("connectedDebugAndroidTest")
    // Some AGP versions provide a createDebugAndroidTestCoverageReport task; include a soft dependency by name if present in the project.
    // We'll attempt to run it if the task exists at runtime.

    doLast {
        val docsInstrDir = File(project.rootDir, "docs/test_reports/android_instrumentation")
        if (!docsInstrDir.exists()) {
            docsInstrDir.mkdirs()
        }

        val buildDir = layout.buildDirectory.get().asFile

        // Copy instrumentation test results (connected)
        val instrResultsSource = File(buildDir, "outputs/androidTest-results/connected")
        val instrResultsDest = File(docsInstrDir, "test-results")
        if (instrResultsSource.exists()) {
            copy {
                from(instrResultsSource)
                into(instrResultsDest)
            }
            println("✓ Instrumentation test results copied to: ${instrResultsDest.absolutePath}")
        }

        // Copy connected coverage reports (location may vary across AGP versions)
        val possibleCoverageDirs = listOf(
            File(buildDir, "reports/coverage/connected/debug"),
            File(buildDir, "reports/coverage/connected")
        )

        val coverageReportDest = File(docsInstrDir, "coverage-report")
        var foundCoverage = false
        for (src in possibleCoverageDirs) {
            if (src.exists()) {
                copy {
                    from(src)
                    into(coverageReportDest)
                }
                println("✓ Instrumentation coverage copied from ${src.absolutePath} to ${coverageReportDest.absolutePath}")
                foundCoverage = true
                break
            }
        }

        // Copy coverage XML if present
        val possibleXmls = listOf(
            File(buildDir, "reports/coverage/connected/debug/report.xml"),
            File(buildDir, "reports/coverage/connected/report.xml")
        )
        for (xml in possibleXmls) {
            if (xml.exists()) {
                copy {
                    from(xml)
                    into(docsInstrDir)
                    rename { "coverage.xml" }
                }
                println("✓ Instrumentation coverage XML copied to: ${File(docsInstrDir, "coverage.xml").absolutePath}")
                break
            }
        }

        if (!foundCoverage) {
            println("! No instrumentation coverage report found in expected locations. Ensure AGP generated coverage HTML and XML.")
        }

        println("\n========================================")
        println("Instrumentation Reports Generated Successfully!")
        println("========================================")
        println("View instrumentation test results: file://${instrResultsDest.absolutePath}")
        println("View instrumentation coverage report (if available): file://${coverageReportDest.absolutePath}/index.html")
        println("========================================\n")
    }
}

// Add a task alias to run both unit and instrumentation reporting tasks
tasks.register("testWithAllReports") {
    group = "verification"
    description = "Runs unit tests + instrumentation tests (connected) and generates reports in docs/test_reports/*"
    dependsOn("generateTestReports", "generateInstrumentationReports")
}

// Add a convenience task alias for backward compatibility
tasks.register("testWithReports") {
    group = "verification"
    description = "Runs unit tests and generates reports in docs/test_reports/android (alias for generateTestReports)"
    dependsOn("generateTestReports")
}
