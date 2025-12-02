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
    androidTestImplementation(libs.androidx.junit)
    androidTestImplementation(libs.androidx.espresso.core)
    androidTestImplementation("androidx.compose.ui:ui-test-junit4:1.9.5")
    debugImplementation(libs.androidx.compose.ui.tooling)
    debugImplementation(libs.androidx.compose.ui.test.manifest)
}

// Custom task to generate unified test and coverage reports in docs/android
tasks.register("generateTestReports") {
    group = "reporting"
    description = "Generates HTML test reports and coverage reports in docs/android"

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

// Add a task alias for convenience
tasks.register("testWithReports") {
    group = "verification"
    description = "Runs all tests and generates reports in docs/android (alias for generateTestReports)"
    dependsOn("generateTestReports")
}

