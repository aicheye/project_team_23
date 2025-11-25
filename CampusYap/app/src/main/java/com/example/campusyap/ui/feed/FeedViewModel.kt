package com.example.campusyap.ui.feed

import android.util.Log
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class FeedViewModel(
    private val repository: PostRepository = PostRepository()
) : ViewModel() {

    private val _uiState = MutableStateFlow(FeedUIState())
    val uiState: StateFlow<FeedUIState> = _uiState

    fun refreshPosts(lat: Double = 43.4723, lon: Double = -80.5449) {
        Log.wtf("Loog", "Refreshing posts")
        _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
        viewModelScope.launch {
            val result = repository.getPosts(lat, lon)
            result.onSuccess { posts ->
                Log.wtf("Loog", "Fetched ${posts.size} posts")
                _uiState.value = FeedUIState(posts = posts)
            }.onFailure { e ->
                Log.wtf("Loog", "Error fetching posts", e)
                _uiState.value = FeedUIState(errorMessage = e.message)
            }
        }
    }
}
