package com.campusyap.ui.feed

import android.content.Intent
import android.util.Log
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.material3.pulltorefresh.PullToRefreshBox
import androidx.compose.material3.pulltorefresh.rememberPullToRefreshState
import androidx.compose.material3.pulltorefresh.PullToRefreshDefaults.Indicator
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ChatBubbleOutline
import androidx.compose.material.icons.filled.AccessTime
import androidx.compose.material.icons.filled.ThumbUp
import androidx.compose.material.icons.filled.ThumbDown
import androidx.compose.material.icons.filled.Whatshot
import androidx.compose.material.icons.filled.TrendingUp
import androidx.compose.material.icons.filled.LocationOff
import androidx.compose.material.icons.filled.ErrorOutline
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.outlined.ThumbUp
import androidx.compose.material.icons.outlined.ThumbDown
import com.campusyap.ui.postdetail.PostDetailActivity
import com.campusyap.ui.theme.UniversityPurple
import com.campusyap.ui.theme.CleanWhite
import com.campusyap.ui.theme.CampusGold
import com.campusyap.ui.theme.DeepCharcoal
import com.campusyap.ui.theme.LightGold

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FeedScreen(
    lat: Double?,
    lon: Double?,
    refreshId: Int = 0,
    modifier: Modifier = Modifier,
    scaffoldPadding: PaddingValues = PaddingValues(),
    isLoadingLocation: Boolean = false,
    onRefreshLocation: () -> Unit = {},
    feedViewModel: FeedViewModel = viewModel()
) {
    val uiState by feedViewModel.uiState.collectAsState()
    val context = LocalContext.current
    
    LaunchedEffect(Unit) {
        feedViewModel.toasts.collect { msg ->
            android.widget.Toast.makeText(context, msg, android.widget.Toast.LENGTH_SHORT).show()
        }
    }

    val isRefreshing = uiState.isLoading || isLoadingLocation
    val pullRefreshState = rememberPullToRefreshState()

    // Fetch posts when location becomes available
    LaunchedEffect(lat, lon) {
        if (lat != null && lon != null) {
            feedViewModel.refreshPosts(lat = lat, lon = lon)
        }
    }

    Box(
        modifier = modifier.fillMaxSize()
    ) {
        PullToRefreshBox(
            isRefreshing = isRefreshing,
            state = pullRefreshState,
            onRefresh = {
                // Use the same location coordinates on refresh (no GPS re-fetch)
                feedViewModel.refreshPosts(lat = lat, lon = lon)
            },
            indicator = {
                Indicator(
                    modifier = Modifier.align(Alignment.TopCenter),
                    isRefreshing = isRefreshing,
                    containerColor = MaterialTheme.colorScheme.primaryContainer,
                    color = MaterialTheme.colorScheme.onPrimaryContainer,
                    state = pullRefreshState
                )
            },
            modifier = Modifier.fillMaxSize()
        ) {
            when {
                // Show loading spinner when loading and no posts yet
                isRefreshing && uiState.posts.isEmpty() && uiState.errorMessage == null -> {
                    Column(
                        modifier = Modifier
                            .align(Alignment.Center)
                            .padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(48.dp),
                            color = CampusGold,
                            strokeWidth = 4.dp
                        )
                        Spacer(modifier = Modifier.height(16.dp))
                        Text(
                            text = "Finding posts near you...",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
                
                uiState.errorMessage != null -> {
                    uiState.errorMessage?.let { error ->
                        val isGeofenceError = error.contains("outside", ignoreCase = true)
                        
                        Column(
                            modifier = Modifier
                                .align(Alignment.Center)
                                .padding(32.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                            verticalArrangement = Arrangement.Center
                        ) {
                            // Icon based on error type
                            Card(
                                colors = CardDefaults.cardColors(
                                    containerColor = if (isGeofenceError) 
                                        CampusGold.copy(alpha = 0.15f) 
                                    else 
                                        MaterialTheme.colorScheme.errorContainer
                                ),
                                shape = MaterialTheme.shapes.large,
                                modifier = Modifier.padding(bottom = 24.dp)
                            ) {
                                Column(
                                    modifier = Modifier.padding(24.dp),
                                    horizontalAlignment = Alignment.CenterHorizontally
                                ) {
                                    Icon(
                                        imageVector = if (isGeofenceError) 
                                            Icons.Default.LocationOff
                                        else
                                            Icons.Default.ErrorOutline,
                                        contentDescription = null,
                                        modifier = Modifier.size(64.dp),
                                        tint = if (isGeofenceError) CampusGold else MaterialTheme.colorScheme.error
                                    )
                                    
                                    Spacer(modifier = Modifier.height(16.dp))
                                    
                                    Text(
                                        text = if (isGeofenceError) "Outside Campus" else "Oops!",
                                        style = MaterialTheme.typography.headlineSmall,
                                        color = MaterialTheme.colorScheme.onSurface
                                    )
                                    
                                    Spacer(modifier = Modifier.height(8.dp))
                                    
                                    Text(
                                        text = if (isGeofenceError) 
                                            "You're outside the campus area.\nMove closer to campus to view and create posts."
                                        else 
                                            error,
                                        style = MaterialTheme.typography.bodyMedium,
                                        textAlign = androidx.compose.ui.text.style.TextAlign.Center,
                                        color = MaterialTheme.colorScheme.onSurfaceVariant
                                    )
                                }
                            }
                            
                            // Refresh button - fetches fresh GPS location
                            Button(
                                onClick = { onRefreshLocation() },
                                colors = ButtonDefaults.buttonColors(
                                    containerColor = CampusGold,
                                    contentColor = DeepCharcoal
                                ),
                                modifier = Modifier.fillMaxWidth(0.6f),
                                enabled = !isLoadingLocation
                            ) {
                                if (isLoadingLocation) {
                                    CircularProgressIndicator(
                                        modifier = Modifier.size(18.dp),
                                        color = DeepCharcoal,
                                        strokeWidth = 2.dp
                                    )
                                } else {
                                    Icon(
                                        imageVector = Icons.Default.Refresh,
                                        contentDescription = null,
                                        modifier = Modifier.size(18.dp)
                                    )
                                }
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(if (isLoadingLocation) "Getting Location..." else "Check Again")
                            }
                        }
                    }
                }

                uiState.posts.isEmpty() -> {
                    Column(
                        modifier = Modifier
                            .align(Alignment.Center)
                            .padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Icon(
                            imageVector = Icons.Default.ChatBubbleOutline,
                            contentDescription = null,
                            modifier = Modifier.size(64.dp),
                            tint = MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.5f)
                        )
                        Spacer(modifier = Modifier.height(16.dp))
                        Text(
                            text = "No posts nearby",
                            style = MaterialTheme.typography.titleMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                        Spacer(modifier = Modifier.height(4.dp))
                        Text(
                            text = "Be the first to start a conversation!",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.7f)
                        )
                    }
                }

                else -> {
                    val layoutDirection = LocalLayoutDirection.current
                    val startPadding = scaffoldPadding.calculateStartPadding(layoutDirection)
                    val endPadding = scaffoldPadding.calculateEndPadding(layoutDirection)
                    val topPadding = scaffoldPadding.calculateTopPadding()
                    val bottomPadding = scaffoldPadding.calculateBottomPadding()

                    LazyColumn(
                        modifier = Modifier.fillMaxSize(),
                        contentPadding = PaddingValues(
                            start = startPadding + 16.dp,
                            end = endPadding + 16.dp,
                            top = topPadding + 16.dp,
                            bottom = bottomPadding + 16.dp
                        ),
                        verticalArrangement = Arrangement.spacedBy(16.dp)
                    ) {
                        // --- INLINE CREATE POST ---
                        item {
                           CreatePostCard(
                               content = uiState.newPostContent,
                               isPosting = uiState.isPosting,
                               onContentChange = { feedViewModel.updateNewPostContent(it) },
                               onPostClick = { feedViewModel.createPost(lat, lon) }
                           )
                        }

                        // --- SORT BUTTONS ---
                        item {
                            SortButtonRow(
                                selectedSort = uiState.selectedSort,
                                onSortSelected = { feedViewModel.setSortOption(it, lat, lon) }
                            )
                        }

                        items(uiState.posts) { post ->
                            PostItem(post = post, feedViewModel = feedViewModel)
                        }
                    }
                }
            }
        }
    }
}

// Issue #13: Voting UI logic handled in PostItem via FeedViewModel

@Composable
fun PostItem(post: Post, feedViewModel: FeedViewModel) {
    val context = LocalContext.current
    val uiState by feedViewModel.uiState.collectAsState()
    val voteState = uiState.votesByPostId[post.id] ?: VoteState.NONE
    val upSelected = voteState == VoteState.UP
    val downSelected = voteState == VoteState.DOWN

    Card(
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface,
        ),
        modifier = Modifier
            .fillMaxWidth()
            .clickable {
                Log.d("FeedScreen", "Post tapped: ${post.id}")
                val intent = Intent(context, PostDetailActivity::class.java)
                intent.putExtra("postId", post.id)
                context.startActivity(intent)
            },
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp),
        shape = MaterialTheme.shapes.medium
    ) {
        Column(
            modifier = Modifier.padding(16.dp)
        ) {
            // Post Content
            Text(
                text = post.content,
                style = MaterialTheme.typography.bodyLarge
            )

            Spacer(modifier = Modifier.height(16.dp))
            HorizontalDivider(color = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.08f))
            Spacer(modifier = Modifier.height(12.dp))

            // Metadata Row
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                // Voting with Score - Like/Dislike buttons
                Row(verticalAlignment = Alignment.CenterVertically) {
                    IconButton(onClick = { feedViewModel.vote(post.id, "up") }, modifier = Modifier.size(32.dp)) {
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
                    IconButton(onClick = { feedViewModel.vote(post.id, "down") }, modifier = Modifier.size(32.dp)) {
                        Icon(
                            imageVector = if (downSelected) Icons.Filled.ThumbDown else Icons.Outlined.ThumbDown,
                            contentDescription = "Dislike",
                            tint = if (downSelected) UniversityPurple else MaterialTheme.colorScheme.onSurfaceVariant,
                            modifier = Modifier.size(20.dp)
                        )
                    }
                }

                // Replies
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Default.ChatBubbleOutline,
                        contentDescription = "Replies",
                        tint = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.size(18.dp)
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(
                        text = "${post.replyCount}",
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

@Composable
fun SortButtonRow(
    selectedSort: String,
    onSortSelected: (String) -> Unit
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        SortButton(
            label = "Hot",
            icon = Icons.Default.Whatshot,
            isSelected = selectedSort == "hot",
            onClick = { onSortSelected("hot") },
            modifier = Modifier.weight(1f)
        )
        SortButton(
            label = "New",
            icon = Icons.Default.AccessTime,
            isSelected = selectedSort == "new",
            onClick = { onSortSelected("new") },
            modifier = Modifier.weight(1f)
        )
        SortButton(
            label = "Top",
            icon = Icons.Default.TrendingUp,
            isSelected = selectedSort == "top",
            onClick = { onSortSelected("top") },
            modifier = Modifier.weight(1f)
        )
    }
}

@Composable
fun SortButton(
    label: String,
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    isSelected: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    val containerColor = if (isSelected) CampusGold else LightGold
    val contentColor = if (isSelected) DeepCharcoal else DeepCharcoal

    Button(
        onClick = onClick,
        modifier = modifier.height(40.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = containerColor,
            contentColor = contentColor
        ),
        contentPadding = PaddingValues(horizontal = 8.dp)
    ) {
        Icon(
            imageVector = icon,
            contentDescription = label,
            modifier = Modifier.size(18.dp)
        )
        Spacer(modifier = Modifier.width(4.dp))
        Text(label, style = MaterialTheme.typography.labelMedium)
    }
}
