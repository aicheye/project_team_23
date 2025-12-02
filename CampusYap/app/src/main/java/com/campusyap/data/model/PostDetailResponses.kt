package com.campusyap.data.model

data class PostResponse(
    val post: PostDto
)

data class RepliesResponse(
    val replies: List<ReplyDto>
)
