package com.campusyap.ui.feed

data class Post(
    val id: String,
    val content: String,
    val score: Int,
    val replyCount: Int,
    val timeAgo: String
)
