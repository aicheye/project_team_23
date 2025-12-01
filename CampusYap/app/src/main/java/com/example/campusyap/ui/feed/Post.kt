package com.example.campusyap.ui.feed

data class Post(
    val id: String,
    val content: String,
    val timeAgo: String,
    val replyCount: Int,
    val score: Int
)
