package com.example.campusyap.ui.vote

import android.widget.Toast
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.example.campusyap.network.VoteService
import com.example.campusyap.network.VoteRequest
import kotlinx.coroutines.launch

@Composable
fun PostItem(
    postId: Int,
    initialScore: Int = 10,
    initialUserVote: Int = 0
) {
    var score by remember { mutableStateOf(initialScore) }
    var userVote by remember { mutableStateOf(initialUserVote) }

    val context = LocalContext.current
    val controller = VoteController()
    val scope = rememberCoroutineScope()

    Column(Modifier.padding(16.dp)) {

        // TEMP POST CONTENT
        Text(
            text = "Example Post Content for Post #$postId",
            modifier = Modifier.padding(bottom = 12.dp)
        )

        VoteControls(
            postId = postId,
            initialScore = score,
            initialUserVote = userVote,
            onVote = { voteType ->

                // store old values → rollback if needed
                val oldScore = score
                val oldVote = userVote

                // optimistic UI update
                val (newScore, newVote) =
                    controller.applyVote(score, userVote, voteType)

                score = newScore
                userVote = newVote

                // API call
                scope.launch {
                    try {
                        val response = VoteService.api.sendVote(
                            postId,
                            VoteRequest(vote_type = newVote)
                        )

                        if (!response.isSuccessful) {
                            // API FAILURE → rollback
                            score = oldScore
                            userVote = oldVote
                            Toast.makeText(context, "Vote failed", Toast.LENGTH_SHORT).show()
                        } else {
                            Toast.makeText(context, "Vote saved!", Toast.LENGTH_SHORT).show()
                        }

                    } catch (e: Exception) {
                        // NETWORK FAILURE → rollback
                        score = oldScore
                        userVote = oldVote
                        Toast.makeText(context, "Connection error", Toast.LENGTH_SHORT).show()
                    }
                }
            }
        )
    }
}
