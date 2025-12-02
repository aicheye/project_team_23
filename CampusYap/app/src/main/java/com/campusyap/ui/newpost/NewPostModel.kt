package com.campusyap.ui.newpost

import android.app.Application
import android.util.Log
import androidx.lifecycle.AndroidViewModel
import com.campusyap.data.api.RetrofitInstance
import com.campusyap.data.model.CreatePostRequest
import com.campusyap.data.preferences.PreferencesManager
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

data class NewPostUIState(
    val content: String = "",
    val isPosting: Boolean = false,
    val errorMessage: String? = null,
    val success: Boolean = false
)

class NewPostViewModel(
    application: Application
) : AndroidViewModel(application) {

    // Initialize PreferencesManager inside the class so the ViewModel has a single-arg constructor
    private val preferencesManager: PreferencesManager = PreferencesManager(application.applicationContext)

    private val _uiState = MutableStateFlow(NewPostUIState())
    val uiState: StateFlow<NewPostUIState> = _uiState

    private val apiService = RetrofitInstance.apiService

    fun updateContent(newContent: String) {
        _uiState.value = _uiState.value.copy(content = newContent)
    }

    suspend fun postContent(latitude: Double = 43.4723, longitude: Double = -80.5449): Boolean {
        val content = _uiState.value.content.trim()
        if (content.isEmpty() || content.length > 200) {
            _uiState.value = _uiState.value.copy(errorMessage = "Content must be 1-200 characters")
            return false
        }

        _uiState.value = _uiState.value.copy(isPosting = true, errorMessage = null)

        return try {
            val token = preferencesManager.getOrCreateDeviceId()
            val authHeader = "Bearer $token"

            val request = CreatePostRequest(
                content = content,
                latitude = latitude,
                longitude = longitude
            )

            val response = apiService.createPost(authHeader, request)

            if (response.isSuccessful) {
                _uiState.value = _uiState.value.copy(isPosting = false, success = true)
                true
            } else {
                _uiState.value = _uiState.value.copy(
                    isPosting = false,
                    errorMessage = response.errorBody()?.string() ?: "Failed to create post"
                )
                false
            }
        } catch (e: Exception) {
            Log.e("NewPostVM", "Error creating post: ${e.message}")
            _uiState.value = _uiState.value.copy(
                isPosting = false,
                errorMessage = e.message ?: "Failed to create post"
            )
            false
        }
    }
}
