package com.example.campusyap.ui.feed

import android.app.Application
import android.util.Log
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.campusyap.data.api.RetrofitInstance
import com.example.campusyap.data.preferences.PreferencesManager
import com.example.campusyap.data.repository.PostRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class FeedViewModel(
    application: Application,
    private val repository: PostRepository = PostRepository(RetrofitInstance.apiService, PreferencesManager(application.applicationContext))
) : AndroidViewModel(application) {

    // Secondary constructor that takes only Application so the default AndroidViewModelFactory
    // (which looks for a constructor with a single Application parameter via reflection)
    // can successfully instantiate this ViewModel.
    constructor(application: Application) : this(
        application,
        PostRepository(RetrofitInstance.apiService, PreferencesManager(application.applicationContext))
    )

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
}
