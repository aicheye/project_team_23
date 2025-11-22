package com.example.campusyap

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.example.campusyap.ui.theme.CampusYapTheme
import com.example.campusyap.ui.vote.PostItem

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            CampusYapTheme {
                PostItem(
                    postId = 1,
                    initialScore = 10,
                    initialUserVote = 0
                )
            }
        }
    }
}
