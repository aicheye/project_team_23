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
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.asSharedFlow
import android.content.Context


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
    private val sharedPrefs = application.getSharedPreferences("campusyap_prefs", Context.MODE_PRIVATE)

    private val _toasts = MutableSharedFlow<String>()
    val toasts = _toasts.asSharedFlow()
    private val _uiState = MutableStateFlow(FeedUIState(
        selectedSort = sharedPrefs.getString("feed_sort", "hot") ?: "hot"
    ))
    val uiState: StateFlow<FeedUIState> = _uiState
    fun getVote(postId: String): VoteState {
        val raw = sharedPrefs.getString("vote_$postId", "NONE") ?: "NONE"
        return runCatching { VoteState.valueOf(raw) }.getOrDefault(VoteState.NONE)
    }

    fun setVote(postId: String, vote: VoteState) {
        sharedPrefs.edit().putString("vote_$postId", vote.name).apply()
    }

    fun refreshPosts(lat: Double? = 43.4723, lon: Double? = -80.5449, sort: String? = null) {
        val sortToUse = sort ?: _uiState.value.selectedSort
        Log.wtf("Loog", "Refreshing posts with sort=$sortToUse")
        _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
        viewModelScope.launch {
            val result = repository.getPosts(lat, lon, sortToUse)
            result.onSuccess { posts ->
                Log.wtf("Loog", "Fetched ${posts.size} posts")
                // Load persisted vote states for all fetched posts
                val persistedVotes = posts.associate { post -> 
                    post.id to getVote(post.id) 
                }
                _uiState.value = _uiState.value.copy(
                    posts = posts,
                    isLoading = false,
                    errorMessage = null,
                    votesByPostId = _uiState.value.votesByPostId + persistedVotes
                )
            }.onFailure { e ->
                // Avoid printing the whole stacktrace to the logcat for expected HTTP errors
                Log.wtf("Loog", "Error fetching posts: ${e.message}")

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

    fun setSortOption(sort: String, lat: Double?, lon: Double?) {
        _uiState.value = _uiState.value.copy(selectedSort = sort)
        sharedPrefs.edit().putString("feed_sort", sort).apply()
        refreshPosts(lat, lon, sort)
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

    // --- Voting Logic ---

    fun vote(postId: String, voteType: String) {
        val desired = when (voteType.lowercase()) {
            "up" -> VoteState.UP
            "down" -> VoteState.DOWN
            else -> VoteState.NONE
        }

        val current = _uiState.value.votesByPostId[postId] ?: getVote(postId)

        if (current == desired) {
            viewModelScope.launch { _toasts.emit("Already voted") }
            return
        }

        fun scoreDelta(from: VoteState, to: VoteState): Int = when (from to to) {
            VoteState.NONE to VoteState.UP -> 1
            VoteState.NONE to VoteState.DOWN -> -1
            VoteState.UP to VoteState.DOWN -> -2
            VoteState.DOWN to VoteState.UP -> 2
            else -> 0
        }

        val postsBefore = _uiState.value.posts
        val votesBefore = _uiState.value.votesByPostId

        val delta = scoreDelta(current, desired)

        val updatedPosts = postsBefore.map { p ->
            if (p.id == postId) p.copy(score = p.score + delta) else p
        }
        val updatedVotes = votesBefore.toMutableMap().apply { put(postId, desired) }

        _uiState.value = _uiState.value.copy(
            posts = updatedPosts,
            votesByPostId = updatedVotes
        )

        viewModelScope.launch {
            val result = repository.vote(postId, voteType)

            result.onSuccess {
                setVote(postId, desired)
                _toasts.emit("Voted!")
            }.onFailure {
                // revert on failure
                _uiState.value = _uiState.value.copy(
                    posts = postsBefore,
                    votesByPostId = votesBefore
                )
                _toasts.emit("Vote failed")
            }
        }
    }
}
