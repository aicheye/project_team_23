package com.campusyap.ui.newpost

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import com.campusyap.ui.theme.CampusYapTheme

class NewPostActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            CampusYapTheme {
                NewPostScreen(
                    viewModel = NewPostViewModel(application),
                    onPostSuccess = { finish() }, // closes activity and returns to feed
                    onBack = { finish() }
                )
            }
        }
    }
}
