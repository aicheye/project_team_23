package com.campusyap.data.model

// Request body for creating a post
data class CreatePostRequest(
    val content: String,
    val latitude: Double,
    val longitude: Double
)

// Response returned by the backend
data class CreatePostResponse(
    val message: String,
    val post: PostDto // reuse your existing PostDto or Post class
)
