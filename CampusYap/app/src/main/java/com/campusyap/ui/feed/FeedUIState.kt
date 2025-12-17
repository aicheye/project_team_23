package com.campusyap.ui.feed
enum class VoteState { NONE, UP, DOWN }
data class FeedUIState(
    val posts: List<Post> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val votesByPostId: Map<String, VoteState> = emptyMap()
)
