package com.campusyap.data.repository

import com.campusyap.data.api.CampusYapApiService
import com.campusyap.data.model.ConfirmResponse
import com.campusyap.data.model.VerifyRequest
import com.campusyap.data.model.VerifyResponse
import retrofit2.Response

class VerificationRepository(private val apiService: CampusYapApiService) {

    suspend fun requestVerification(email: String, deviceId: String): Response<VerifyResponse> {
        return apiService.requestVerification(VerifyRequest(email, deviceId))
    }

    suspend fun confirmVerification(token: String): Response<ConfirmResponse> {
        return apiService.confirmVerification(token)
    }

    suspend fun checkVerificationStatus(deviceId: String): Response<ConfirmResponse> {
        return apiService.checkVerificationStatus(deviceId)
    }
}
