package com.campusyap.ui.postdetail

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class PostDetailActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val postId = intent.getStringExtra("postId") ?: ""

        setContent {
            // Use a Surface for proper background color handling
            Surface(
                modifier = Modifier.fillMaxSize(),
                color = MaterialTheme.colorScheme.background
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(16.dp)
                ) {
                    // 1. The Back Button
                    BackButton { finish() }

                    Spacer(modifier = Modifier.height(8.dp))

                    // 2. The Screen Content
                    // IMPORTANT: Wrap in a Box with weight(1f) to prevent content
                    // from being pushed off-screen by the back button.
                    Box(modifier = Modifier.weight(1f)) {
                        PostDetailScreen(postId = postId)
                    }
                }
            }
        }
    }
}

@Composable
fun BackButton(onBack: () -> Unit) {
    Button(onClick = onBack) {
        Text(text = "Back")
    }
}