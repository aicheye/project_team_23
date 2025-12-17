package com.campusyap.ui.feed

import android.app.Application
import android.util.Log
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.campusyap.data.api.RetrofitInstance
import com.campusyap.data.preferences.PreferencesManager
import com.campusyap.data.repository.PostRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

import com.campusyap.data.model.CreatePostRequest // helper
import com.campusyap.data.model.PostDto // helper
import com.campusyap.utils.formatRelativeTime // helper
import com.campusyap.ui.feed.Post // helper



class FeedViewModel(
    application: Application
) : AndroidViewModel(application) {
    
    // Initialize preferences manager
    private val preferencesManager: PreferencesManager = PreferencesManager(application.applicationContext)

    // Initialize repository using the application context so the ViewModel has a single-arg constructor
    private val repository: PostRepository = PostRepository(
        RetrofitInstance.apiService,
        preferencesManager
    )
    
    private val apiService = RetrofitInstance.apiService

    private val _uiState = MutableStateFlow(FeedUIState())
    val uiState: StateFlow<FeedUIState> = _uiState

    fun refreshPosts(lat: Double? = 43.4723, lon: Double? = -80.5449) {
        Log.wtf("Loog", "Refreshing posts")
        _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
        viewModelScope.launch {
            val result = repository.getPosts(lat, lon)
            result.onSuccess { posts ->
                Log.wtf("Loog", "Fetched ${'$'}{posts.size} posts")
                _uiState.value = FeedUIState(posts = posts)
            }.onFailure { e ->
                // Avoid printing the whole stacktrace to the logcat for expected HTTP errors
                Log.wtf("Loog", "Error fetching posts: ${'$'}{e.message}")

                val message = when {
                    e.message?.contains("401") == true || e.message?.contains("Unauthorized", ignoreCase = true) == true ->
                        "Device not verified — please complete verification to view posts."
                    e.message != null -> e.message!!
                    else -> "Failed to fetch posts"
                }

                _uiState.value = FeedUIState(errorMessage = message)
            }
        }
    }

    // --- New Post Logic ---

    fun updateNewPostContent(content: String) {
        _uiState.value = _uiState.value.copy(newPostContent = content)
    }

    fun createPost(lat: Double? = 43.4723, lon: Double? = -80.5449) {
        val content = _uiState.value.newPostContent.trim()
        if (content.isBlank()) return

        _uiState.value = _uiState.value.copy(isPosting = true, errorMessage = null, postSuccess = false)

        viewModelScope.launch {
            try {
                val token = preferencesManager.getOrCreateDeviceId()
                val authHeader = "Bearer $token"
                val request = CreatePostRequest(
                    content = content,
                    latitude = lat ?: 43.4723,
                    longitude = lon ?: -80.5449
                )

                val response = apiService.createPost(authHeader, request)

                if (response.isSuccessful) {
                    Log.d("FeedVM", "Post created successfully")
                    // Clear input and refresh feed
                    _uiState.value = _uiState.value.copy(
                        isPosting = false,
                        newPostContent = "",
                        postSuccess = true
                    )
                    refreshPosts(lat, lon)
                } else {
                    _uiState.value = _uiState.value.copy(
                        isPosting = false,
                        errorMessage = "Failed to post: ${response.code()}"
                    )
                }
            } catch (e: Exception) {
                Log.e("FeedVM", "Error creating post", e)
                _uiState.value = _uiState.value.copy(
                    isPosting = false,
                    errorMessage = e.message ?: "Unknown error"
                )
            }
        }
    }

    fun clearPostSuccess() {
        _uiState.value = _uiState.value.copy(postSuccess = false)
    }
}
