package com.campusyap.ui.postdetail

import android.app.Application
import android.util.Log
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.campusyap.data.api.RetrofitInstance
import com.campusyap.data.model.PostDto
import com.campusyap.data.model.RepliesResponse
import com.campusyap.data.model.PostResponse
import com.campusyap.data.preferences.PreferencesManager
import com.campusyap.ui.feed.Post
import com.campusyap.utils.formatRelativeTime
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import com.campusyap.data.model.ReplyRequest
import retrofit2.Response // Ensure retrofit2 imports are present
import retrofit2.http.Body
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import com.campusyap.data.repository.PostRepository
import com.campusyap.ui.feed.VoteState
import android.content.Context


data class PostDetailUIState(
    val post: Post? = null,
    val replies: List<Reply> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    // Inline reply state
    val replyContent: String = "",
    val isSendingReply: Boolean = false,
    val replySuccess: Boolean = false,
    // Voting state
    val voteState: VoteState = VoteState.NONE
)

class PostDetailViewModel(
    application: Application
) : AndroidViewModel(application) {

    private val preferencesManager: PreferencesManager = PreferencesManager(application.applicationContext)

    private val _uiState = MutableStateFlow(PostDetailUIState(isLoading = true))
    val uiState: StateFlow<PostDetailUIState> = _uiState

    // Ensure RetrofitInstance.apiService has the new postReply method!
    private val apiService = RetrofitInstance.apiService
    private val repository = PostRepository(apiService, preferencesManager)
    private val sharedPrefs = application.getSharedPreferences("campusyap_prefs", Context.MODE_PRIVATE)

    fun loadPost(postId: String) {
        _uiState.value = _uiState.value.copy(isLoading = true, errorMessage = null)
        viewModelScope.launch {
            try {
                val token = preferencesManager.getOrCreateDeviceId()
                val authHeader = "Bearer $token"

                val response = apiService.getPost(postId = postId, authorization = authHeader)

                if (response.isSuccessful) {
                    val postResponse: PostResponse? = response.body()
                    val postDto: PostDto? = postResponse?.post
                    if (postDto != null) {
                        _uiState.value = _uiState.value.copy(
                            post = Post(
                                id = postDto.id,
                                content = postDto.content,
                                score = postDto.score,
                                replyCount = postDto.reply_count,
                                timeAgo = formatRelativeTime(postDto.created_at)
                            ),
                            isLoading = false
                        )
                        Log.d("PostDetailVM", "Loaded post ${postDto.id}")
                    } else {
                        _uiState.value = _uiState.value.copy(
                            errorMessage = "Post not found",
                            isLoading = false
                        )
                        Log.w("PostDetailVM", "Post body null for $postId")
                    }
                } else {
                    _uiState.value = _uiState.value.copy(
                        errorMessage = "Failed to load post: ${response.code()}",
                        isLoading = false
                    )
                    Log.w("PostDetailVM", "Error response: ${response.code()}")
                }

            } catch (e: Exception) {
                Log.e("PostDetailVM", "Exception loading post: ${e.message}", e)
                _uiState.value = _uiState.value.copy(
                    errorMessage = e.message ?: "Failed to load post",
                    isLoading = false
                )
            }
        }
    }

    fun loadReplies(postId: String) {
        viewModelScope.launch {
            try {
                val token = preferencesManager.getOrCreateDeviceId()
                val authHeader = "Bearer $token"

                val response = apiService.getReplies(postId = postId, authorization = authHeader)

                if (response.isSuccessful) {
                    val repliesResponse: RepliesResponse? = response.body()
                    val repliesDto: List<com.campusyap.data.model.ReplyDto> = repliesResponse?.replies ?: emptyList()
                    val replies: List<Reply> = repliesDto.map { dto ->
                        Reply(
                            id = dto.id,
                            postId = dto.post_id,
                            content = dto.content,
                            timeAgo = formatRelativeTime(dto.created_at)
                        )
                    }
                    _uiState.value = _uiState.value.copy(replies = replies)
                    Log.d("PostDetailVM", "Loaded ${replies.size} replies for post $postId")
                } else {
                    _uiState.value = _uiState.value.copy(
                        errorMessage = "Failed to load replies: ${response.code()}"
                    )
                    Log.w("PostDetailVM", "Error response loading replies: ${response.code()}")
                }
            } catch (e: Exception) {
                Log.e("PostDetailVM", "Exception loading replies: ${e.message}", e)
                _uiState.value = _uiState.value.copy(
                    errorMessage = e.message ?: "Failed to load replies"
                )
            }
        }
    }

    // --- NEW FUNCTION: Send Reply ---
    
    fun updateReplyContent(content: String) {
        _uiState.value = _uiState.value.copy(replyContent = content)
    }

    fun sendReply(postId: String) {
        val content = _uiState.value.replyContent.trim()
        if (content.isBlank()) return

        _uiState.value = _uiState.value.copy(isSendingReply = true, errorMessage = null)

        viewModelScope.launch {
            try {
                val token = preferencesManager.getOrCreateDeviceId()
                val authHeader = "Bearer $token"
                val requestBody = ReplyRequest(content = content)

                // Call the API endpoint
                val response = apiService.postReply(
                    postId = postId,
                    authorization = authHeader,
                    request = requestBody
                )

                if (response.isSuccessful) {
                    Log.d("PostDetailVM", "Reply sent successfully to post $postId")
                    _uiState.value = _uiState.value.copy(
                        isSendingReply = false,
                        replyContent = "",
                        replySuccess = true
                    )
                    loadReplies(postId) // Refresh list
                } else {
                    Log.w("PostDetailVM", "Error response sending reply: ${response.code()}")
                    _uiState.value = _uiState.value.copy(
                        isSendingReply = false,
                        errorMessage = "Failed to send reply: ${response.code()}"
                    )
                }

            } catch (e: Exception) {
                Log.e("PostDetailVM", "Exception sending reply: ${e.message}", e)
                _uiState.value = _uiState.value.copy(
                    isSendingReply = false,
                    errorMessage = e.message ?: "Failed to send reply"
                )
            }
        }
    }

    // --- Voting Logic ---
    
    private fun getVoteFromPrefs(postId: String): VoteState {
        val raw = sharedPrefs.getString("vote_$postId", "NONE") ?: "NONE"
        return runCatching { VoteState.valueOf(raw) }.getOrDefault(VoteState.NONE)
    }

    private fun setVoteInPrefs(postId: String, vote: VoteState) {
        sharedPrefs.edit().putString("vote_$postId", vote.name).apply()
    }

    fun loadVoteState(postId: String) {
        _uiState.value = _uiState.value.copy(voteState = getVoteFromPrefs(postId))
    }

    fun vote(postId: String, voteType: String) {
        val desired = when (voteType.lowercase()) {
            "up" -> VoteState.UP
            "down" -> VoteState.DOWN
            else -> VoteState.NONE
        }

        val current = _uiState.value.voteState

        if (current == desired) {
            return // Already voted
        }

        fun scoreDelta(from: VoteState, to: VoteState): Int = when (from to to) {
            VoteState.NONE to VoteState.UP -> 1
            VoteState.NONE to VoteState.DOWN -> -1
            VoteState.UP to VoteState.DOWN -> -2
            VoteState.DOWN to VoteState.UP -> 2
            else -> 0
        }

        val postBefore = _uiState.value.post
        val delta = scoreDelta(current, desired)

        // Optimistic update
        postBefore?.let {
            _uiState.value = _uiState.value.copy(
                post = it.copy(score = it.score + delta),
                voteState = desired
            )
        }

        viewModelScope.launch {
            val result = repository.vote(postId, voteType)

            result.onSuccess {
                setVoteInPrefs(postId, desired)
            }.onFailure {
                // Revert on failure
                _uiState.value = _uiState.value.copy(
                    post = postBefore,
                    voteState = current
                )
            }
        }
    }
}
