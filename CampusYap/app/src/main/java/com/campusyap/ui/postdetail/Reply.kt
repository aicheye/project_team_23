package com.campusyap.ui.postdetail


data class Reply(
    val id: String,
    val postId: String,
    val content: String,
    val timeAgo: String
)
