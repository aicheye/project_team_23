package com.campusyap.ui.postdetail

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.foundation.layout.*
import androidx.compose.ui.unit.dp


class PostDetailActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val postId = intent.getStringExtra("postId") ?: ""

        setContent {
            Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
                BackButton { finish() }

                // Your PostDetailScreen composable here
                PostDetailScreen(postId = postId)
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
