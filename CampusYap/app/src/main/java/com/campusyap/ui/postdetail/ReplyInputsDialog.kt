package com.campusyap.ui.postdetail

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp

@Composable
fun ReplyInputDialog(
    postId: String,
    onDismiss: () -> Unit,
    onReplySent: () -> Unit,
    viewModel: PostDetailViewModel
) {
    // State for text input
    var replyText by remember { mutableStateOf(TextFieldValue("")) }

    val maxChars = 200
    val charCount = replyText.text.length

    // Validation: Not blank & under limit
    val isSendEnabled = replyText.text.isNotBlank() && charCount <= maxChars

    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Reply to Post") },
        text = {
            Column {
                OutlinedTextField(
                    value = replyText,
                    onValueChange = { newValue ->
                        if (newValue.text.length <= maxChars) {
                            replyText = newValue
                        }
                    },
                    label = { Text("Your reply") },
                    modifier = Modifier
                        .fillMaxWidth()
                        .heightIn(min = 100.dp),
                    singleLine = false,
                    supportingText = {
                        Text(
                            text = "$charCount / $maxChars",
                            color = if (charCount > maxChars) MaterialTheme.colorScheme.error else Color.Unspecified,
                            modifier = Modifier.fillMaxWidth().wrapContentWidth(Alignment.End)
                        )
                    }
                )
            }
        },
        confirmButton = {
            Button(
                onClick = {
                    viewModel.sendReply(
                        postId = postId,
                        content = replyText.text,
                        onSuccess = onReplySent
                    )
                },
                enabled = isSendEnabled
            ) {
                Text("Send")
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text("Cancel")
            }
        }
    )
}