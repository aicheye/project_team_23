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


class FeedViewModel(
    application: Application
) : AndroidViewModel(application) {

    // Initialize repository using the application context so the ViewModel has a single-arg constructor
    private val repository: PostRepository = PostRepository(
        RetrofitInstance.apiService,
        PreferencesManager(application.applicationContext)
    )
    private val prefs = PreferencesManager(application.applicationContext)
    private val sharedPrefs = application.getSharedPreferences("campusyap_prefs", Context.MODE_PRIVATE)

    private val _toasts = MutableSharedFlow<String>()
    val toasts = _toasts.asSharedFlow()
    private val _uiState = MutableStateFlow(FeedUIState())
    val uiState: StateFlow<FeedUIState> = _uiState
    fun getVote(postId: String): VoteState {
        val raw = sharedPrefs.getString("vote_$postId", "NONE") ?: "NONE"
        return runCatching { VoteState.valueOf(raw) }.getOrDefault(VoteState.NONE)
    }

    fun setVote(postId: String, vote: VoteState) {
        sharedPrefs.edit().putString("vote_$postId", vote.name).apply()
    }

    fun refreshPosts(lat: Double? = 43.4723, lon: Double? = -80.5449) {
        Log.wtf("Loog", "Refreshing posts")
        _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
        viewModelScope.launch {
            val result = repository.getPosts(lat, lon)
            result.onSuccess { posts ->
                Log.wtf("Loog", "Fetched ${'$'}{posts.size} posts")
                _uiState.value = _uiState.value.copy(
                    posts = posts,
                    isLoading = false,
                    errorMessage = null
                )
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
