package com.campusyap.ui.feed

data class FeedUIState(
    val posts: List<Post> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null,
    val newPostContent: String = "",
    val isPosting: Boolean = false,
    val postSuccess: Boolean = false
)
