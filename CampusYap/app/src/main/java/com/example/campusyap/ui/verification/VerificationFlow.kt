package com.example.campusyap.ui.verification

import androidx.compose.foundation.layout.padding
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext

@Composable
fun VerificationFlow(
    viewModel: VerificationViewModel,
    onVerificationComplete: () -> Unit
) {
    val uiState by viewModel.uiState.collectAsState()
    var errorMessage by remember { mutableStateOf<String?>(null) }

    // Show error snackbar
    LaunchedEffect(uiState) {
        if (uiState is VerificationUiState.Error) {
            errorMessage = (uiState as VerificationUiState.Error).message
        }
    }

    // Navigate when verification is successful
    LaunchedEffect(uiState) {
        if (uiState is VerificationUiState.Success) {
            onVerificationComplete()
        }
    }

    Scaffold(
        snackbarHost = {
            if (errorMessage != null) {
                Snackbar(
                    action = {
                        TextButton(onClick = { errorMessage = null }) {
                            Text("Dismiss")
                        }
                    },
                    modifier = Modifier.padding()
                ) {
                    Text(errorMessage ?: "")
                }
            }
        }
    ) { paddingValues ->
        when (val state = uiState) {
            is VerificationUiState.Initial,
            is VerificationUiState.EmailEntry -> {
                EmailEntryScreen(
                    onSendCode = { email ->
                        viewModel.sendVerificationCode(email)
                    },
                    modifier = Modifier.padding(paddingValues)
                )
            }

            is VerificationUiState.Loading -> {
                LoadingScreen(modifier = Modifier.padding(paddingValues))
            }

            is VerificationUiState.TokenEntry -> {
                TokenEntryScreen(
                    email = state.email,
                    onVerify = { token ->
                        viewModel.verifyToken(token)
                    },
                    onBackToEmail = {
                        viewModel.resetToEmailEntry()
                    },
                    modifier = Modifier.padding(paddingValues)
                )
            }

            is VerificationUiState.Error -> {
                // Show the error screen but allow retry
                when {
                    state.message.contains("token", ignoreCase = true) ||
                    state.message.contains("expired", ignoreCase = true) -> {
                        // If it's a token error, show token entry
                        viewModel.resetToEmailEntry()
                        EmailEntryScreen(
                            onSendCode = { email ->
                                viewModel.sendVerificationCode(email)
                            },
                            modifier = Modifier.padding(paddingValues)
                        )
                    }
                    else -> {
                        // For other errors, show email entry
                        EmailEntryScreen(
                            onSendCode = { email ->
                                viewModel.sendVerificationCode(email)
                            },
                            modifier = Modifier.padding(paddingValues)
                        )
                    }
                }
            }

            is VerificationUiState.Success -> {
                // Will navigate away via LaunchedEffect
                LoadingScreen(modifier = Modifier.padding(paddingValues))
            }
        }
    }
}

