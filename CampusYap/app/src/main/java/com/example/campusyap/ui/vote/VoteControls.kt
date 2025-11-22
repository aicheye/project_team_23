package com.example.campusyap.ui.vote

import android.widget.Toast
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Text
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp

@Composable
fun VoteControls(
    postId: Int,
    initialScore: Int,
    initialUserVote: Int,
    onVote: (Int) -> Unit
) {
    var score by remember { mutableStateOf(initialScore) }
    var userVote by remember { mutableStateOf(initialUserVote) }

    val context = LocalContext.current
    val controller = VoteController()

    Column(Modifier.padding(8.dp)) {

        // --- UPVOTE BUTTON ---
        IconButton(
            onClick = {
                val wasSameVote = (userVote == 1)
                val (newScore, newVote) = controller.applyVote(score, userVote, 1)

                if (wasSameVote) {
                    Toast.makeText(context, "Already voted", Toast.LENGTH_SHORT).show()
                } else {
                    Toast.makeText(context, "Voted!", Toast.LENGTH_SHORT).show()
                }

                score = newScore
                userVote = newVote
                onVote(newVote)
            }
        ) {
            Icon(
                imageVector = Icons.Filled.KeyboardArrowUp,
                contentDescription = "Upvote",
                tint = if (userVote == 1) Color.Green else Color.Gray
            )
        }

        // --- SCORE ---
        Text(
            text = score.toString(),
            modifier = Modifier.padding(vertical = 4.dp)
        )

        // --- DOWNVOTE BUTTON ---
        IconButton(
            onClick = {
                val wasSameVote = (userVote == -1)
                val (newScore, newVote) = controller.applyVote(score, userVote, -1)

                if (wasSameVote) {
                    Toast.makeText(context, "Already voted", Toast.LENGTH_SHORT).show()
                } else {
                    Toast.makeText(context, "Voted!", Toast.LENGTH_SHORT).show()
                }

                score = newScore
                userVote = newVote
                onVote(newVote)
            }
        ) {
            Icon(
                imageVector = Icons.Filled.KeyboardArrowDown,
                contentDescription = "Downvote",
                tint = if (userVote == -1) Color.Red else Color.Gray
            )
        }
    }
}
