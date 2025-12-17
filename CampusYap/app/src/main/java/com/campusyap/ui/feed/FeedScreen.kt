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
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import com.campusyap.ui.postdetail.PostDetailActivity

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FeedScreen(
    lat: Double?,
    lon: Double?,
    refreshId: Int = 0,
    modifier: Modifier = Modifier,
    scaffoldPadding: PaddingValues = PaddingValues(),
    feedViewModel: FeedViewModel = viewModel()
) {
    val uiState by feedViewModel.uiState.collectAsState()
    val context = LocalContext.current

    LaunchedEffect(Unit) {
        feedViewModel.toasts.collect { msg ->
            android.widget.Toast.makeText(context, msg, android.widget.Toast.LENGTH_SHORT).show()
        }
    }

    val isRefreshing = uiState.isLoading
    val pullRefreshState = rememberPullToRefreshState()

    // Fetch posts once when screen loads (using real location)
    LaunchedEffect(lat, lon, refreshId) {
        feedViewModel.refreshPosts(lat = lat, lon = lon)
    }

    Box(
        modifier = modifier.fillMaxSize()
    ) {
        PullToRefreshBox(
            isRefreshing = isRefreshing,
            state = pullRefreshState,
            onRefresh = {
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
                uiState.errorMessage != null -> {
                    uiState.errorMessage?.let { error ->
                        Text(
                            text = error,
                            modifier = Modifier.align(Alignment.Center)
                        )
                    }
                }

                uiState.posts.isEmpty() && !isRefreshing -> {
                    Text(
                        text = "No posts nearby",
                        modifier = Modifier.align(Alignment.Center)
                    )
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
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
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
        modifier = Modifier
            .fillMaxWidth()
            .clickable {
                Log.d("FeedScreen", "Post tapped: ${post.id}")
                val intent = Intent(context, PostDetailActivity::class.java)
                intent.putExtra("postId", post.id)
                context.startActivity(intent)
            },
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(text = post.content)
            Spacer(modifier = Modifier.height(8.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.weight(1f)
                ) {
                    IconButton(onClick = { feedViewModel.vote(post.id, "up") }) {
                        Text(
                            "▲",
                            color = if (upSelected) MaterialTheme.colorScheme.primary
                            else MaterialTheme.colorScheme.onSurface
                        )
                    }

                    Text(text = "${post.score}", modifier = Modifier.padding(horizontal = 6.dp))

                    IconButton(onClick = { feedViewModel.vote(post.id, "down") }) {
                        Text(
                            "▼",
                            color = if (downSelected) MaterialTheme.colorScheme.primary
                            else MaterialTheme.colorScheme.onSurface
                        )
                    }
                }

                Text(text = "${post.replyCount} replies", modifier = Modifier.weight(1f), textAlign = TextAlign.Center)
                Text(text = post.timeAgo, modifier = Modifier.weight(1f), textAlign = TextAlign.End)
            }
        }
    }
}

