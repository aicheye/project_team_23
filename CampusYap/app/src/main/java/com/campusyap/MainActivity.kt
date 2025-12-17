package com.campusyap

import android.Manifest
import android.app.AlertDialog
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.calculateEndPadding
import androidx.compose.foundation.layout.calculateStartPadding
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AccountBox
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Home
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.LayoutDirection
import androidx.compose.ui.unit.dp
import androidx.core.app.ActivityCompat
import com.campusyap.ui.feed.FeedScreen
import com.campusyap.ui.newpost.NewPostActivity
import com.campusyap.ui.theme.CampusYapTheme
import com.campusyap.ui.theme.DeepCharcoal
import com.campusyap.ui.theme.CampusGold
import com.google.android.gms.location.FusedLocationProviderClient
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner

class MainActivity : ComponentActivity() {

    companion object {
        private const val REQUEST_LOCATION_PERMISSION = 1001
    }

    private lateinit var fusedLocationClient: FusedLocationProviderClient
    private var currentLat: Double? by mutableStateOf(null)
    private var currentLon: Double? by mutableStateOf(null)
    private var isLoadingLocation: Boolean by mutableStateOf(true)

    // Register for activity result to refresh feed when returning from NewPostActivity
    private val newPostLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) {
        // When returning from creating a post, we want to refresh the feed.
        // However, the FeedScreen is inside the CampusYapApp composable.
        // We can trigger a refresh by recomposing or using a shared ViewModel/Event.
        // A simple way is to just let onResume handle it if we were doing it there,
        // but we removed fetchLocationAndShowApp from onResume to avoid full UI reset.

        // Instead, we can rely on the fact that FeedScreen calls refreshPosts in LaunchedEffect.
        // But LaunchedEffect only runs on initial composition or key change.

        // To force a refresh, we can invalidate the content or signal the FeedViewModel.
        // Since we don't have easy access to the FeedViewModel instance here (it's inside FeedScreen),
        // we might need to restructure slightly or use a shared ViewModel.

        // For now, let's just re-fetch location and show app which will recreate the UI and trigger refresh.
        // It's not the most efficient but it works for "automatically refresh".
        fetchLocationAndShowApp()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        fusedLocationClient = LocationServices.getFusedLocationProviderClient(this)
        
        // Show loading UI immediately
        showMainContent()

        if (PermissionManager.isLocationGranted(this)) {
            PermissionManager.savePermissionState(this, true)
            fetchLocationAndShowApp()
        } else {
            isLoadingLocation = false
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
        isLoadingLocation = true
        try {
            android.util.Log.d("MainActivity", "Fetching location (lastLocation first for speed)...")
            
            // Get fresh location first 
            fusedLocationClient.getCurrentLocation(Priority.PRIORITY_HIGH_ACCURACY, null)
                .addOnSuccessListener { location: android.location.Location? ->
                    if (location != null) {
                        currentLat = location.latitude
                        currentLon = location.longitude
                        android.util.Log.d("MainActivity", "Got fresh location: $currentLat, $currentLon")
                        isLoadingLocation = false
                    } else {
                        // No cached location, need to get fresh (slower)
                        android.util.Log.w("MainActivity", "No cached location, getting fresh GPS...")
                        getFreshLocation()
                    }
                }
                .addOnFailureListener { e: Exception ->
                    android.util.Log.e("MainActivity", "Failed to get fresh location, trying lastLocation", e)
                    getFreshLocation()
                }
        } catch (e: SecurityException) {
            android.util.Log.e("MainActivity", "Location permission denied", e)
            isLoadingLocation = false
        }
    }
    
    private fun getFreshLocation() {
        try {
            fusedLocationClient.getCurrentLocation(Priority.PRIORITY_BALANCED_POWER_ACCURACY, null)
                .addOnSuccessListener { location: android.location.Location? ->
                    if (location != null) {
                        currentLat = location.latitude
                        currentLon = location.longitude
                        android.util.Log.d("MainActivity", "Got fresh location: $currentLat, $currentLon")
                    } else {
                        android.util.Log.w("MainActivity", "No location available at all")
                    }
                    isLoadingLocation = false
                }
                .addOnFailureListener { e: Exception ->
                    android.util.Log.e("MainActivity", "getCurrentLocation failed", e)
                    isLoadingLocation = false
                }
        } catch (e: SecurityException) {
            android.util.Log.e("MainActivity", "Permission denied for getCurrentLocation")
            isLoadingLocation = false
        }
    }

    private fun showMainContent() {
        setContent {
            CampusYapTheme {
                if (PermissionManager.getSavedPermissionState(this)) {
                    CampusYapApp(
                        lat = currentLat,
                        lon = currentLon,
                        isLoadingLocation = isLoadingLocation,
                        onRefreshLocation = { fetchLocationAndShowApp() },
                        onNewPostClick = {
                            val intent = Intent(this, NewPostActivity::class.java)
                            newPostLauncher.launch(intent)
                        }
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
            // We don't call fetchLocationAndShowApp here to avoid resetting the UI content
            // The FeedScreen will handle refreshing data on resume
        }
    }
}


@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CampusYapApp(
    lat: Double?, 
    lon: Double?, 
    isLoadingLocation: Boolean,
    onRefreshLocation: () -> Unit,
    onNewPostClick: () -> Unit
) {
    val context = LocalContext.current

    Scaffold(
        modifier = Modifier.fillMaxSize(),
        topBar = {
            TopAppBar(
                title = { 
                    Text(
                        "CampusYap",
                        style = MaterialTheme.typography.titleLarge
                    ) 
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = DeepCharcoal,
                    titleContentColor = CampusGold,
                    actionIconContentColor = CampusGold
                )
            )
        }
        // FAB removed as requested for inline creation
    ) { padding ->
        FeedScreen(
            modifier = Modifier,
            scaffoldPadding = padding,
            lat = lat,
            lon = lon,
            isLoadingLocation = isLoadingLocation,
            onRefreshLocation = onRefreshLocation
        )
    }
}

@Composable
fun PermissionBlockedScreen() {
    Text(
        "Location permission is required to view the feed.",
        modifier = Modifier.padding(32.dp)
    )
}
