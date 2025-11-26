package com.example.campusyap.ui.verification

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.campusyap.data.preferences.PreferencesManager
import com.example.campusyap.data.repository.VerificationRepository
import com.google.gson.Gson
import com.example.campusyap.data.model.ErrorResponse
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

sealed class VerificationUiState {
    object Initial : VerificationUiState()
    object EmailEntry : VerificationUiState()
    object Loading : VerificationUiState()
    data class TokenEntry(val email: String) : VerificationUiState()
    data class Error(val message: String) : VerificationUiState()
    object Success : VerificationUiState()
}

class VerificationViewModel(
    private val repository: VerificationRepository,
    private val preferencesManager: PreferencesManager
) : ViewModel() {

    private val _uiState = MutableStateFlow<VerificationUiState>(VerificationUiState.Initial)
    val uiState: StateFlow<VerificationUiState> = _uiState.asStateFlow()

    init {
        checkVerificationStatus()
    }

    private fun checkVerificationStatus() {
        viewModelScope.launch {
            try {
                val deviceId = preferencesManager.getOrCreateDeviceId()
                val response = repository.checkVerificationStatus(deviceId)
                if (response.isSuccessful && response.body()?.verified == true) {
                    _uiState.value = VerificationUiState.Success
                } else {
                    _uiState.value = VerificationUiState.EmailEntry
                }
            } catch (e: Exception) {
                _uiState.value = VerificationUiState.EmailEntry
            }
        }
    }

    fun sendVerificationCode(email: String) {
        if (!isValidEmail(email)) {
            _uiState.value = VerificationUiState.Error("Please enter a valid @uwaterloo.ca or @mylaurier.ca email")
            return
        }

        viewModelScope.launch {
            _uiState.value = VerificationUiState.Loading

            try {
                val deviceId = preferencesManager.getOrCreateDeviceId()
                val response = repository.requestVerification(email, deviceId)

                if (response.isSuccessful) {
                    preferencesManager.setUserEmail(email)
                    _uiState.value = VerificationUiState.TokenEntry(email)
                } else {
                    val errorBody = response.errorBody()?.string()
                    val errorMessage = try {
                        Gson().fromJson(errorBody, ErrorResponse::class.java).error
                    } catch (e: Exception) {
                        "Failed to send verification code"
                    }
                    _uiState.value = VerificationUiState.Error(errorMessage)
                }
            } catch (e: Exception) {
                _uiState.value = VerificationUiState.Error("Network error: ${e.message}")
            }
        }
    }

    fun verifyToken(token: String) {
        if (token.length != 6 || !token.all { it.isDigit() }) {
            _uiState.value = VerificationUiState.Error("Please enter a valid 6-digit code")
            return
        }

        viewModelScope.launch {
            _uiState.value = VerificationUiState.Loading

            try {
                val response = repository.confirmVerification(token)

                if (response.isSuccessful && response.body()?.verified == true) {
                    _uiState.value = VerificationUiState.Success
                } else {
                    val errorBody = response.errorBody()?.string()
                    val errorMessage = try {
                        Gson().fromJson(errorBody, ErrorResponse::class.java).error
                    } catch (e: Exception) {
                        "Invalid or expired token"
                    }
                    _uiState.value = VerificationUiState.Error(errorMessage)
                }
            } catch (e: Exception) {
                _uiState.value = VerificationUiState.Error("Network error: ${e.message}")
            }
        }
    }

    fun resetToEmailEntry() {
        _uiState.value = VerificationUiState.EmailEntry
    }

    private fun isValidEmail(email: String): Boolean {
        val emailPattern = Regex("[a-zA-Z0-9._-]+@(uwaterloo.ca|mylaurier.ca)")
        return email.matches(emailPattern)
    }
}
