package com.example.campusyap.data.model

data class VerifyRequest(
    val email: String,
    val device_id: String
)

data class VerifyResponse(
    val message: String
)

data class ConfirmResponse(
    val message: String,
    val email: String,
    val verified: Boolean
)

data class ErrorResponse(
    val error: String,
    val verified: Boolean? = null
)

