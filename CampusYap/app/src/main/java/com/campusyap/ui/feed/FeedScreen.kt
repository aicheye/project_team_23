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
import androidx.compose.foundation.layout.statusBarsPadding

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FeedScreen(
    modifier: Modifier = Modifier,
    scaffoldPadding: PaddingValues = PaddingValues(),
    feedViewModel: FeedViewModel = viewModel(),
    lat: Double?,
    lon: Double?
) {
    val uiState by feedViewModel.uiState.collectAsState()
    val isRefreshing = uiState.isLoading
    val pullRefreshState = rememberPullToRefreshState()

    // Fetch posts once when screen loads (using real location)
    LaunchedEffect(lat, lon) {
        feedViewModel.refreshPosts(lat = lat, lon = lon)
    }

    Box(
        // Add statusBarsPadding so top content doesn't overlap the status bar
        modifier = modifier
            .fillMaxSize()
            .statusBarsPadding()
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
            modifier = modifier
                .fillMaxSize()
                .padding(scaffoldPadding)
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
                            start = startPadding + 8.dp,
                            end = endPadding + 8.dp,
                            top = topPadding + 8.dp,
                            bottom = bottomPadding + 8.dp
                        ),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        items(uiState.posts) { post ->
                            PostItem(post = post)
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun PostItem(post: Post) {
    val context = LocalContext.current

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
        Column(modifier = Modifier.padding(12.dp)) {
            Text(text = post.content)
            Spacer(modifier = Modifier.height(8.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Score: ${post.score}",
                    modifier = Modifier.weight(1f),
                    textAlign = TextAlign.Start
                )
                Text(
                    text = "${post.replyCount} replies",
                    modifier = Modifier.weight(1f),
                    textAlign = TextAlign.Center
                )
                Text(
                    text = post.timeAgo,
                    modifier = Modifier.weight(1f),
                    textAlign = TextAlign.End
                )
            }
        }
    }
}
