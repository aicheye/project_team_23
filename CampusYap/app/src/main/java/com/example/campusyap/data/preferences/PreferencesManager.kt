package com.example.campusyap.data.preferences

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import java.util.UUID

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "campusyap_prefs")

class PreferencesManager(private val context: Context) {

    companion object {
        private val DEVICE_ID_KEY = stringPreferencesKey("device_id")
        private val USER_EMAIL_KEY = stringPreferencesKey("user_email")
    }

    suspend fun getOrCreateDeviceId(): String {
        val currentId = context.dataStore.data.map { it[DEVICE_ID_KEY] }.first()
        return if (currentId != null) {
            currentId
        } else {
            val newId = UUID.randomUUID().toString()
            context.dataStore.edit {
                it[DEVICE_ID_KEY] = newId
            }
            newId
        }
    }

    suspend fun setUserEmail(email: String) {
        context.dataStore.edit { preferences ->
            preferences[USER_EMAIL_KEY] = email
        }
    }

    val userEmail: Flow<String> = context.dataStore.data.map {
        it[USER_EMAIL_KEY] ?: ""
    }
}
