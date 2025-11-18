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
import android.app.AlertDialog
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountBox
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Home
import androidx.compose.material3.Icon
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.adaptive.navigationsuite.NavigationSuiteScaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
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

@PreviewScreenSizes
@Composable
fun CampusYapApp() {
    var currentDestination by rememberSaveable { mutableStateOf(AppDestinations.HOME) }

    NavigationSuiteScaffold(
        navigationSuiteItems = {
            AppDestinations.entries.forEach {
                item(
                    icon = { Icon(it.icon, contentDescription = it.label) },
                    label = { Text(it.label) },
                    selected = it == currentDestination,
                    onClick = { currentDestination = it }
                )
            }
        }
    ) {
        Scaffold(modifier = Modifier.fillMaxSize()) { innerPadding ->
            Greeting(
                name = "Android",
                modifier = Modifier.padding(innerPadding)
            )
        }
    }
}

enum class AppDestinations(val label: String, val icon: ImageVector) {
    HOME("Home", Icons.Default.Home),
    FAVORITES("Favorites", Icons.Default.Favorite),
    PROFILE("Profile", Icons.Default.AccountBox),
}

@Composable
fun Greeting(name: String, modifier: Modifier = Modifier) {
    Text("Hello $name!", modifier = modifier)
}

@Composable
fun PermissionBlockedScreen() {
    Text(
        "Location permission is required to view the feed.",
        modifier = Modifier.padding(32.dp)
    )
}
