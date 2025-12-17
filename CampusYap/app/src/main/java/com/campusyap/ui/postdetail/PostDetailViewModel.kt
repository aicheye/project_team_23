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


data class PostDetailUIState(
    val post: Post? = null,
    val replies: List<Reply> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    // Inline reply state
    val replyContent: String = "",
    val isSendingReply: Boolean = false,
    val replySuccess: Boolean = false
)

class PostDetailViewModel(
    application: Application
) : AndroidViewModel(application) {

    private val preferencesManager: PreferencesManager = PreferencesManager(application.applicationContext)

    private val _uiState = MutableStateFlow(PostDetailUIState(isLoading = true))
    val uiState: StateFlow<PostDetailUIState> = _uiState

    // Ensure RetrofitInstance.apiService has the new postReply method!
    private val apiService = RetrofitInstance.apiService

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
}
