package com.example.campusyap.data.model

// Models matching the API response for posts
data class PostDto(
    val id: String,
    val content: String,
    val created_at: String,
    val reply_count: Int,
    val score: Int
)

data class PostsResponse(
    val posts: List<PostDto>
)

