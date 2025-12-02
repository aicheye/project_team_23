pluginManagement {
    repositories {
        // Keep repositories broad to avoid blocking plugin artifacts
        google()
        maven { url = uri("https://maven.google.com") }
        mavenCentral()
        gradlePluginPortal()
    }
    plugins {
        // Explicitly register the Kotlin Compose compiler Gradle plugin so subprojects can apply
        // `id("org.jetbrains.kotlin.plugin.compose")` without needing to provide a version there.
        id("org.jetbrains.kotlin.plugin.compose") version "2.2.21"
    }
    resolutionStrategy {
        // Ensure Android Gradle Plugin IDs are resolved from the appropriate Google/Maven module
        eachPlugin {
            if (requested.id.id == "com.android.application" || requested.id.id == "com.android.library") {
                useModule("com.android.tools.build:gradle:${requested.version}")
            }
            if (requested.id.id.startsWith("org.jetbrains.kotlin.")) {
                // Only map Kotlin plugin ids to the kotlin-gradle-plugin module when a version is present.
                // If requested.version is null, we avoid calling useModule (which would create a 'null' artifact).
                if (requested.version != null) {
                    useModule("org.jetbrains.kotlin:kotlin-gradle-plugin:${requested.version}")
                }
            }
        }
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "CampusYap"
include(":app")
