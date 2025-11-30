package com.example.campusyap

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import android.app.AlertDialog
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountBox
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Home
import androidx.compose.material3.*
import androidx.compose.material3.adaptive.navigationsuite.NavigationSuiteScaffold
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.LayoutDirection
import com.example.campusyap.ui.feed.FeedScreen
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.tooling.preview.PreviewScreenSizes
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import com.example.campusyap.ui.theme.CampusYapTheme
import androidx.compose.ui.unit.dp


class MainActivity : ComponentActivity() {

    companion object {
        private const val REQUEST_LOCATION_PERMISSION = 1001
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        // First-launch: check permission
        if (PermissionManager.isLocationGranted(this)) {
            PermissionManager.savePermissionState(this, true)
            showMainContent()
        } else {
            requestLocationPermission()
        }
    }

    private fun showMainContent() {
        setContent {
            CampusYapTheme {
                if (PermissionManager.getSavedPermissionState(this)) {
                    CampusYapApp()
                } else {
                    PermissionBlockedScreen()
                }
            }
        }
    }

    private fun requestLocationPermission() {
        ActivityCompat.requestPermissions(
            this,
            arrayOf(Manifest.permission.ACCESS_FINE_LOCATION),
            REQUEST_LOCATION_PERMISSION
        )
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)

        if (requestCode != REQUEST_LOCATION_PERMISSION) return

        if (grantResults.isNotEmpty() &&
            grantResults[0] == PackageManager.PERMISSION_GRANTED
        ) {
            // Granted
            PermissionManager.savePermissionState(this, true)
            showMainContent()
        } else {
            // Denied
            PermissionManager.savePermissionState(this, false)

            val shouldShowRationale =
                ActivityCompat.shouldShowRequestPermissionRationale(
                    this,
                    Manifest.permission.ACCESS_FINE_LOCATION
                )

            if (shouldShowRationale) {
                showRationaleDialog()
            } else {
                showGoToSettingsDialog()
            }
        }
    }

    private fun showRationaleDialog() {
        AlertDialog.Builder(this)
            .setTitle("Location required")
            .setMessage("CampusYap needs your location to show posts near campus.")
            .setPositiveButton("Try again") { _, _ ->
                requestLocationPermission()
            }
            .setNegativeButton("Exit app") { _, _ ->
                finish()
            }
            .setCancelable(false)
            .show()
    }

    private fun showGoToSettingsDialog() {
        AlertDialog.Builder(this)
            .setTitle("Enable location in settings")
            .setMessage("Location access is disabled. You can enable it in Settings.")
            .setPositiveButton("Open Settings") { _, _ ->
                val intent = Intent(
                    Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                    Uri.fromParts("package", packageName, null)
                )
                startActivity(intent)
            }
            .setNegativeButton("Exit app") { _, _ -> finish() }
            .setCancelable(false)
            .show()
    }

    // Retry after coming back from settings
    override fun onResume() {
        super.onResume()

        if (PermissionManager.isLocationGranted(this)) {
            PermissionManager.savePermissionState(this, true)
            showMainContent()
        }
    }
}

@Composable
fun CampusYapApp() {
    var currentDestination by remember { mutableStateOf(AppDestinations.HOME) }

    NavigationSuiteScaffold(
        navigationSuiteItems = {
            AppDestinations.entries.forEach { destination ->
                item(
                    icon = {
                        Icon(destination.icon, contentDescription = destination.label)
                    },
                    label = { Text(destination.label) },
                    selected = destination == currentDestination,
                    onClick = { currentDestination = destination }
                )
            }
        }
    ) {
        Scaffold(modifier = Modifier.fillMaxSize()) { padding ->
            // Remove top padding so the FeedScreen content can extend to the top of the window.
            // Keep start/end and bottom padding to avoid overlapping navigation bars.
            val start = padding.calculateStartPadding(LayoutDirection.Ltr)
            val end = padding.calculateEndPadding(LayoutDirection.Ltr)
            val bottom = padding.calculateBottomPadding()

            when (currentDestination) {
                AppDestinations.HOME -> FeedScreen(
                    modifier = Modifier.padding(start = start, end = end, bottom = bottom),
                    scaffoldPadding = padding
                )
                AppDestinations.FAVORITES -> Text(
                    text = "Favorites",
                    modifier = Modifier.padding(padding)
                )
                AppDestinations.PROFILE -> Text(
                    text = "Profile",
                    modifier = Modifier.padding(padding)
                )
            }
        }
    }
}

enum class AppDestinations(
    val label: String,
    val icon: ImageVector
) {
    HOME("Home", Icons.Default.Home),
    FAVORITES("Favorites", Icons.Default.Favorite),
    PROFILE("Profile", Icons.Default.AccountBox),
}
