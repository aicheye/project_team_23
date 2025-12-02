package com.campusyap

import android.content.Context
import android.content.pm.PackageManager
import androidx.core.content.ContextCompat
import androidx.core.content.edit

object PermissionManager {

    private const val PREFS = "app_prefs"
    private const val KEY_LOCATION_GRANTED = "location_granted"

    // Check if the user granted FINE_LOCATION permission
    fun isLocationGranted(context: Context): Boolean {
        return ContextCompat.checkSelfPermission(
            context,
            android.Manifest.permission.ACCESS_FINE_LOCATION
        ) == PackageManager.PERMISSION_GRANTED
    }

    // Save the permission result so the app knows if the user denied
    fun savePermissionState(context: Context, granted: Boolean) {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        prefs.edit { putBoolean(KEY_LOCATION_GRANTED, granted) }
    }

    // Retrieve previously saved permission state
    fun getSavedPermissionState(context: Context): Boolean {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        return prefs.getBoolean(KEY_LOCATION_GRANTED, false)
    }
}
