package com.example.campusyap.ui.feed

data class FeedUIState(
    val posts: List<Post> = emptyList(),
    val isLoading: Boolean = false,
    val errorMessage: String? = null
)
