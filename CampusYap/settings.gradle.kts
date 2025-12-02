pluginManagement {
    repositories {
        // Keep repositories broad to avoid blocking plugin artifacts
        google()
        maven { url = uri("https://maven.google.com") }
        mavenCentral()
        gradlePluginPortal()
    }
    resolutionStrategy {
        // Ensure Android Gradle Plugin IDs are resolved from the appropriate Google/Maven module
        eachPlugin {
            if (requested.id.id == "com.android.application" || requested.id.id == "com.android.library") {
                useModule("com.android.tools.build:gradle:${requested.version}")
            }
            if (requested.id.id.startsWith("org.jetbrains.kotlin.")) {
                // Resolve Kotlin plugins via Gradle Plugin Portal or Maven Central using the module coordinates
                useModule("org.jetbrains.kotlin:kotlin-gradle-plugin:${requested.version}")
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
