package com.campusyap.ui.postdetail

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChatBubbleOutline
import androidx.compose.material.icons.filled.AccessTime
import androidx.compose.material.icons.filled.ThumbUp
import androidx.compose.material.icons.filled.ThumbDown
import androidx.compose.material.icons.outlined.ThumbUp
import androidx.compose.material.icons.outlined.ThumbDown
import com.campusyap.ui.theme.DeepCharcoal
import com.campusyap.ui.theme.CleanWhite
import com.campusyap.ui.theme.UniversityPurple
import com.campusyap.ui.feed.VoteState

@Composable
fun PostDetailScreen(
    postId: String,
    viewModel: PostDetailViewModel = viewModel()
) {
    val uiState by viewModel.uiState.collectAsState()



    LaunchedEffect(postId) {
        viewModel.loadPost(postId)
        viewModel.loadReplies(postId)
        viewModel.loadVoteState(postId)
    }

    Box(modifier = Modifier.fillMaxSize()) {
        when {
            uiState.isLoading -> {
                CircularProgressIndicator(modifier = Modifier.align(Alignment.Center))
            }
            uiState.errorMessage != null -> {
                Text(
                    text = uiState.errorMessage ?: "Unknown error",
                    modifier = Modifier.align(Alignment.Center)
                )
            }
            else -> {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    // Main Post Card
                    uiState.post?.let { post ->
                        item {
                            Card(
                                colors = CardDefaults.cardColors(
                                    containerColor = MaterialTheme.colorScheme.surface,
                                ),
                                modifier = Modifier.fillMaxWidth(),
                                elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
                                shape = MaterialTheme.shapes.medium
                            ) {
                                Column(modifier = Modifier.padding(16.dp)) {
                                    Text(
                                        text = post.content,
                                        style = MaterialTheme.typography.bodyLarge
                                    )
                                    
                                    Spacer(modifier = Modifier.height(16.dp))
                                    HorizontalDivider(color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.08f))
                                    Spacer(modifier = Modifier.height(12.dp))

                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween,
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        // Voting with Like/Dislike buttons
                                        val upSelected = uiState.voteState == VoteState.UP
                                        val downSelected = uiState.voteState == VoteState.DOWN
                                        Row(verticalAlignment = Alignment.CenterVertically) {
                                            IconButton(onClick = { viewModel.vote(post.id, "up") }, modifier = Modifier.size(32.dp)) {
                                                Icon(
                                                    imageVector = if (upSelected) Icons.Filled.ThumbUp else Icons.Outlined.ThumbUp,
                                                    contentDescription = "Like",
                                                    tint = if (upSelected) UniversityPurple else MaterialTheme.colorScheme.onSurfaceVariant,
                                                    modifier = Modifier.size(20.dp)
                                                )
                                            }
                                            Text(
                                                text = "${post.score}",
                                                style = MaterialTheme.typography.labelSmall,
                                                color = MaterialTheme.colorScheme.onSurfaceVariant
                                            )
                                            IconButton(onClick = { viewModel.vote(post.id, "down") }, modifier = Modifier.size(32.dp)) {
                                                Icon(
                                                    imageVector = if (downSelected) Icons.Filled.ThumbDown else Icons.Outlined.ThumbDown,
                                                    contentDescription = "Dislike",
                                                    tint = if (downSelected) UniversityPurple else MaterialTheme.colorScheme.onSurfaceVariant,
                                                    modifier = Modifier.size(20.dp)
                                                )
                                            }
                                        }

                                        // Replies Count
                                        Row(verticalAlignment = Alignment.CenterVertically) {
                                            Icon(
                                                imageVector = Icons.Default.ChatBubbleOutline,
                                                contentDescription = "Replies",
                                                tint = MaterialTheme.colorScheme.onSurfaceVariant,
                                                modifier = Modifier.size(18.dp)
                                            )
                                            Spacer(modifier = Modifier.width(4.dp))
                                            Text(
                                                text = "${post.replyCount} replies",
                                                style = MaterialTheme.typography.labelSmall,
                                                color = MaterialTheme.colorScheme.onSurfaceVariant
                                            )
                                        }

                                        // Time
                                        Row(verticalAlignment = Alignment.CenterVertically) {
                                            Icon(
                                                imageVector = Icons.Default.AccessTime,
                                                contentDescription = "Time",
                                                tint = MaterialTheme.colorScheme.onSurfaceVariant,
                                                modifier = Modifier.size(16.dp)
                                            )
                                            Spacer(modifier = Modifier.width(4.dp))
                                            Text(
                                                text = post.timeAgo,
                                                style = MaterialTheme.typography.labelSmall,
                                                color = MaterialTheme.colorScheme.onSurfaceVariant
                                            )
                                        }
                                    }
                                }
                            }
                        }
                    }

                    // Inline Reply Input
                    item {
                        CreateReplyCard(
                            content = uiState.replyContent,
                            isSending = uiState.isSendingReply,
                            onContentChange = { viewModel.updateReplyContent(it) },
                            onReplyClick = { viewModel.sendReply(postId) }
                        )
                    }

                    // Replies Header
                    if (uiState.replies.isNotEmpty()) {
                        item {
                            Text(
                                text = "Replies",
                                style = MaterialTheme.typography.titleMedium,
                                color = MaterialTheme.colorScheme.onBackground,
                                modifier = Modifier.padding(vertical = 8.dp)
                            )
                        }
                    }

                    // Replies List
                    items(uiState.replies) { reply ->
                        Card(
                            colors = CardDefaults.cardColors(
                                containerColor = CleanWhite,
                            ),
                            shape = MaterialTheme.shapes.medium,
                            modifier = Modifier.fillMaxWidth(),
                            elevation = CardDefaults.cardElevation(defaultElevation = 1.dp)
                        ) {
                            Column(modifier = Modifier.padding(12.dp)) {
                                Text(
                                    text = reply.content,
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = DeepCharcoal
                                )
                                Spacer(modifier = Modifier.height(8.dp))
                                Text(
                                    text = reply.timeAgo,
                                    style = MaterialTheme.typography.labelSmall,
                                    color = DeepCharcoal.copy(alpha = 0.7f)
                                )
                            }
                        }
                    }
                }
            }
        }

    }
}
