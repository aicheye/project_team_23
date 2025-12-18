package com.campusyap.ui.postdetail

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.campusyap.ui.theme.CleanWhite
import com.campusyap.ui.theme.UniversityPurple

@Composable
fun CreateReplyCard(
    content: String,
    isSending: Boolean,
    onContentChange: (String) -> Unit,
    onReplyClick: () -> Unit
) {
    Card(
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surface,
        ),
        modifier = Modifier.fillMaxWidth(),
        elevation = CardDefaults.cardElevation(defaultElevation = 1.dp),
        shape = MaterialTheme.shapes.medium
    ) {
        Column(
            modifier = Modifier.padding(8.dp)
        ) {
            OutlinedTextField(
                value = content,
                onValueChange = onContentChange,
                placeholder = { Text("Add a reply...", style = MaterialTheme.typography.bodyLarge) },
                modifier = Modifier.fillMaxWidth(),
                minLines = 1,
                maxLines = 4,
                textStyle = MaterialTheme.typography.bodyLarge,
                shape = RoundedCornerShape(8.dp),
                colors = OutlinedTextFieldDefaults.colors(
                    focusedContainerColor = MaterialTheme.colorScheme.surface,
                    unfocusedContainerColor = MaterialTheme.colorScheme.surface,
                    focusedBorderColor = MaterialTheme.colorScheme.primary,
                    unfocusedBorderColor = MaterialTheme.colorScheme.onSurface.copy(alpha = 0.3f)
                )
            )
            Spacer(modifier = Modifier.height(8.dp))
            IconButton(
                onClick = onReplyClick,
                enabled = content.isNotBlank() && !isSending,
                modifier = Modifier.align(Alignment.End).size(36.dp),
                shape = RoundedCornerShape(8.dp),
                colors = IconButtonDefaults.iconButtonColors(
                    containerColor = UniversityPurple,
                    contentColor = CleanWhite,
                    disabledContainerColor = UniversityPurple.copy(alpha = 0.5f),
                    disabledContentColor = CleanWhite.copy(alpha = 0.5f)
                )
            ) {
                if (isSending) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(16.dp),
                        color = CleanWhite,
                        strokeWidth = 2.dp
                    )
                } else {
                    Icon(
                        imageVector = Icons.AutoMirrored.Filled.Send,
                        contentDescription = "Send Reply",
                        modifier = Modifier.size(18.dp)
                    )
                }
            }
        }
    }
}



