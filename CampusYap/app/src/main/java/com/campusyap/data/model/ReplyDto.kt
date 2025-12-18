package com.campusyap.data.model

data class ReplyDto(
    val id: String,
    val post_id: String,
    val content: String,
    val created_at: String
)
