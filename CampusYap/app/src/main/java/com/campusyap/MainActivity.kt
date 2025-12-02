package com.campusyap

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
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountBox
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Add
import androidx.compose.material3.Icon
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.MaterialTheme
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
import com.campusyap.ui.theme.CampusYapTheme
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import com.campusyap.ui.feed.FeedScreen
import com.campusyap.ui.theme.CampusYapTheme
import com.campusyap.PermissionManager
import com.google.android.gms.location.FusedLocationProviderClient
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority
import androidx.compose.ui.platform.LocalContext
import com.campusyap.ui.newpost.NewPostActivity

class MainActivity : ComponentActivity() {

    companion object {
        private const val REQUEST_LOCATION_PERMISSION = 1001
    }

    private lateinit var fusedLocationClient: FusedLocationProviderClient
    private var currentLat: Double? = null
    private var currentLon: Double? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this)

        if (PermissionManager.isLocationGranted(this)) {
            PermissionManager.savePermissionState(this, true)
            fetchLocationAndShowApp()
        } else {
            requestLocationPermission()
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
            PermissionManager.savePermissionState(this, true)
            fetchLocationAndShowApp()
        } else {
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
            .setPositiveButton("Try again") { _, _ -> requestLocationPermission() }
            .setNegativeButton("Exit app") { _, _ -> finish() }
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

    private fun fetchLocationAndShowApp() {
        try {
            fusedLocationClient.lastLocation.addOnSuccessListener { location ->
                if (location != null) {
                    currentLat = location.latitude
                    currentLon = location.longitude
                    showMainContent()
                } else {
                    // fallback: get fresh location
                    fusedLocationClient.getCurrentLocation(Priority.PRIORITY_HIGH_ACCURACY, null)
                        .addOnSuccessListener { loc ->
                            currentLat = loc?.latitude
                            currentLon = loc?.longitude
                            showMainContent()
                        }
                }
            }
        } catch (_: SecurityException) {
            showMainContent()
        }
    }

    private fun showMainContent() {
        setContent {
            CampusYapTheme {
                if (PermissionManager.getSavedPermissionState(this)) {
                    CampusYapApp(
                        lat = currentLat,
                        lon = currentLon
                    )
                } else {
                    PermissionBlockedScreen()
                }
            }
        }
    }

    override fun onResume() {
        super.onResume()
        if (PermissionManager.isLocationGranted(this)) {
            PermissionManager.savePermissionState(this, true)
            fetchLocationAndShowApp()
        }
    }
}


@Composable
fun CampusYapApp(lat: Double?, lon: Double?) {
    var currentDestination by rememberSaveable { mutableStateOf(AppDestinations.HOME) }

    val context = LocalContext.current

    NavigationSuiteScaffold(
        navigationSuiteItems = {
            AppDestinations.entries.forEach { destination ->
                item(
                    icon = { Icon(destination.icon, contentDescription = destination.label) },
                    label = { Text(destination.label) },
                    selected = destination == currentDestination,
                    onClick = { currentDestination = destination }
                )
            }
        }
    ) {
        Scaffold(modifier = Modifier.fillMaxSize(), floatingActionButton = {
            // Only show FAB on the Home destination
            if (currentDestination == AppDestinations.HOME) {
                FloatingActionButton(
                    onClick = {
                        // Start the existing NewPostActivity
                        val intent = Intent(context, NewPostActivity::class.java)
                        context.startActivity(intent)
                    },
                    containerColor = MaterialTheme.colorScheme.primary
                ) {
                    Icon(Icons.Default.Add, contentDescription = "Add post")
                }
            }
        }) { padding ->
            val start = padding.calculateStartPadding(LayoutDirection.Ltr)
            val end = padding.calculateEndPadding(LayoutDirection.Ltr)
            val bottom = padding.calculateBottomPadding()

            when (currentDestination) {
                AppDestinations.HOME -> FeedScreen(
                    modifier = Modifier.padding(start = start, end = end, bottom = bottom),
                    lat = lat,
                    lon = lon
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

enum class AppDestinations(val label: String, val icon: ImageVector) {
    HOME("Home", Icons.Default.Home),
    FAVORITES("Favorites", Icons.Default.Favorite),
    PROFILE("Profile", Icons.Default.AccountBox),
}

@Composable
fun PermissionBlockedScreen() {
    Text(
        "Location permission is required to view the feed.",
        modifier = Modifier.padding(32.dp)
    )
}
