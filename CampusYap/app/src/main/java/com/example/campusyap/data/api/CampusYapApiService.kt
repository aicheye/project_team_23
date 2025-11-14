package com.example.campusyap.data.api

import com.example.campusyap.data.model.ConfirmResponse
import com.example.campusyap.data.model.VerifyRequest
import com.example.campusyap.data.model.VerifyResponse
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path

interface CampusYapApiService {

    @POST("/api/verify")
    suspend fun requestVerification(
        @Body request: VerifyRequest
    ): Response<VerifyResponse>

    @GET("/api/confirm/{token}")
    suspend fun confirmVerification(
        @Path("token") token: String
    ): Response<ConfirmResponse>

    @GET("/api/verify/{deviceId}")
    suspend fun checkVerificationStatus(
        @Path("deviceId") deviceId: String
    ): Response<ConfirmResponse>
}
