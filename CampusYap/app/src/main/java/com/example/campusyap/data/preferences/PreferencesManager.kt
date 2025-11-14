package com.example.campusyap.data.preferences

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import java.util.UUID

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "campusyap_prefs")

class PreferencesManager(private val context: Context) {

    companion object {
        private val DEVICE_ID_KEY = stringPreferencesKey("device_id")
        private val IS_VERIFIED_KEY = booleanPreferencesKey("is_verified")
        private val USER_EMAIL_KEY = stringPreferencesKey("user_email")
    }

    val deviceId: Flow<String> = context.dataStore.data.map { preferences ->
        preferences[DEVICE_ID_KEY] ?: ""
    }

    val isVerified: Flow<Boolean> = context.dataStore.data.map { preferences ->
        preferences[IS_VERIFIED_KEY] ?: false
    }

    val userEmail: Flow<String> = context.dataStore.data.map { preferences ->
        preferences[USER_EMAIL_KEY] ?: ""
    }

    suspend fun getOrCreateDeviceId(): String {
        var id = ""
        context.dataStore.edit { preferences ->
            id = preferences[DEVICE_ID_KEY] ?: run {
                val newId = UUID.randomUUID().toString()
                preferences[DEVICE_ID_KEY] = newId
                newId
            }
        }
        return id
    }

    suspend fun setVerified(verified: Boolean) {
        context.dataStore.edit { preferences ->
            preferences[IS_VERIFIED_KEY] = verified
        }
    }

    suspend fun setUserEmail(email: String) {
        context.dataStore.edit { preferences ->
            preferences[USER_EMAIL_KEY] = email
        }
    }

    suspend fun clearVerification() {
        context.dataStore.edit { preferences ->
            preferences[IS_VERIFIED_KEY] = false
            preferences[USER_EMAIL_KEY] = ""
        }
    }
}

