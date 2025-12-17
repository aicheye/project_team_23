package com.campusyap.ui.feed
enum class VoteState { NONE, UP, DOWN }
data class FeedUIState(
    val posts: List<Post> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val newPostContent: String = "",
    val isPosting: Boolean = false,
    val postSuccess: Boolean = false,
    val votesByPostId: Map<String, VoteState> = emptyMap(),
    val selectedSort: String = "hot",
    val hasShownGeofenceSuccess: Boolean = false
)
