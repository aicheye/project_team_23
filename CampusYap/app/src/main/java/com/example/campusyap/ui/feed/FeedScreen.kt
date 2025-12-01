package com.example.campusyap.ui.feed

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
import androidx.compose.ui.platform.LocalLayoutDirection
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.compose.ui.tooling.preview.Preview

import android.util.Log

@OptIn(ExperimentalMaterial3Api::class)
@Composable
@Preview
fun FeedScreen(
    modifier: Modifier = Modifier,
    // accept the scaffold padding so we can add the navigation bar bottom padding to the
    // LazyColumn contentPadding (prevents the list from being cut off by nav bars)
    scaffoldPadding: PaddingValues = PaddingValues(),
    feedViewModel: FeedViewModel = viewModel()
) {
    val uiState by feedViewModel.uiState.collectAsState()
    val isRefreshing = uiState.isLoading

    val pullRefreshState = rememberPullToRefreshState()

    LaunchedEffect(Unit) {
        feedViewModel.refreshPosts()
    }

    // Make the root Box fill the full size without top padding so content can reach the
    // top of the screen. Apply padding only horizontally inside the pull-to-refresh box.
    Box(
        modifier = modifier
            .fillMaxSize()
    ) {
        PullToRefreshBox(
            isRefreshing = isRefreshing,
            state = pullRefreshState,
            onRefresh = { feedViewModel.refreshPosts(lat = 43.4723, lon = -80.5449) },
            indicator = {
                Indicator(
                    modifier = Modifier.align(Alignment.TopCenter),
                    isRefreshing = isRefreshing,
                    containerColor = MaterialTheme.colorScheme.primaryContainer,
                    color = MaterialTheme.colorScheme.onPrimaryContainer,
                    state = pullRefreshState
                )
            },
            // Use the incoming modifier so scaffold padding (start/end/bottom) is preserved,
            // then add horizontal padding for visual spacing.
            modifier = modifier
                .fillMaxSize()
                .padding(horizontal = 8.dp)
        ) {
            Log.wtf("Loog", "Rendering FeedScreen")
            when {
                uiState.errorMessage != null -> {
                    // Error state
                    uiState.errorMessage?.let { error ->
                        Text(text = error, modifier = Modifier.align(Alignment.Center))
                    }
                }
                uiState.posts.isEmpty() && !isRefreshing -> {
                    // Empty state
                    Text(
                        text = "No posts nearby",
                        modifier = Modifier.align(Alignment.Center)
                    )
                }
                else -> {
                    // Feed list
                    // Calculate absolute scaffold paddings so we can add them to the
                    // LazyColumn contentPadding (start/end/bottom are important for nav bars).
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
    Card(
        modifier = Modifier.fillMaxWidth(),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            Text(text = post.content)
            Spacer(modifier = Modifier.height(8.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                verticalAlignment = Alignment.CenterVertically
            ) {
                // Distribute the three pieces (score, replies, time) evenly and align
                // their text so they don't wrap awkwardly along the card edge.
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
