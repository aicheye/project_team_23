package com.campusyap.ui.newpost

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import com.campusyap.ui.theme.CampusYapTheme

class NewPostActivity : ComponentActivity() {
    // Use the Activity viewModels delegate so the ViewModel is created outside composition
    private val viewModel: NewPostViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            CampusYapTheme {
                NewPostScreen(
                    viewModel = viewModel,
                    onPostSuccess = { finish() }, // closes activity and returns to feed
                    onBack = { finish() }
                )
            }
        }
    }
}
